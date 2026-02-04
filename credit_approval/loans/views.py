from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Customer, Loan
from .serializers import RegisterSerializer, CustomerSerializer, CheckEligibilitySerializer, CreateLoanSerializer, LoanSerializer
from decimal import Decimal
from datetime import date, timedelta
import math


def calculate_emi(principal: Decimal, annual_rate: Decimal, tenure_months: int) -> Decimal:
    if annual_rate == 0 or tenure_months == 0:
        return principal / Decimal(tenure_months or 1)
    r = (annual_rate / Decimal(100)) / Decimal(12)
    r_float = float(r)
    n = tenure_months
    emi = principal * Decimal(r_float * (1 + r_float) ** n / ((1 + r_float) ** n - 1))
    return emi.quantize(Decimal('0.01'))


def compute_credit_score(customer: Customer) -> int:
    loans = customer.loans.all()
    total_on_time = sum([l.emis_paid_on_time for l in loans])
    total_emis = sum([l.tenure for l in loans])
    on_time_ratio = (total_on_time / total_emis) if total_emis > 0 else 1
    on_time_score = on_time_ratio * 40

    num_loans = loans.count()
    if num_loans <= 1:
        num_loans_score = 20
    elif num_loans <= 3:
        num_loans_score = 15
    elif num_loans <= 5:
        num_loans_score = 10
    else:
        num_loans_score = 5

    current_year = date.today().year
    active_this_year = any([l.start_date and l.start_date.year == current_year for l in loans])
    activity_score = 10 if active_this_year else 5

    sum_current_loans = sum([l.loan_amount for l in loans if l.status == 'active'])
    if customer.approved_limit and sum_current_loans > customer.approved_limit:
        return 0
    available_ratio = float((customer.approved_limit - sum_current_loans) / customer.approved_limit) if customer.approved_limit else 0
    available_ratio = max(0.0, min(1.0, available_ratio))
    loan_volume_score = available_ratio * 30

    score = on_time_score + num_loans_score + activity_score + loan_volume_score
    return int(round(score))


class RegisterView(APIView):
    def post(self, request):
        s = RegisterSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data
        monthly = Decimal(data['monthly_income'])
        approved = Decimal(36) * monthly
        # round to nearest lakh (100000)
        approved = (approved / Decimal(100000)).quantize(Decimal('1')) * Decimal(100000)
        customer = Customer.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            age=data['age'],
            monthly_income=monthly,
            phone_number=data['phone_number'],
            approved_limit=approved,
        )
        out = CustomerSerializer(customer).data
        out['customer_id'] = out.pop('id')
        out['name'] = f"{customer.first_name} {customer.last_name}"
        return Response(out, status=status.HTTP_201_CREATED)


def evaluate_eligibility_for(customer, loan_amount, interest_rate, tenure):
    score = compute_credit_score(customer)
    # sum of current EMIs
    current_emis = sum([float(l.monthly_repayment) for l in customer.loans.filter(status='active')])
    if current_emis > float(customer.monthly_income) * 0.5:
        return {
            'customer_id': customer.id,
            'approval': False,
            'reason': 'Current EMIs > 50% of monthly salary',
            'credit_score': score,
        }

    approved = False
    corrected_rate = float(interest_rate)
    rate = float(interest_rate)
    if score > 50:
        approved = True
    elif 30 < score <= 50:
        if rate > 12:
            approved = True
        else:
            corrected_rate = 12.0
    elif 10 < score <= 30:
        if rate > 16:
            approved = True
        else:
            corrected_rate = 16.0
    else:
        approved = False

    if sum([float(l.loan_amount) for l in customer.loans.filter(status='active')]) + float(loan_amount) > float(customer.approved_limit):
        return {
            'customer_id': customer.id,
            'approval': False,
            'reason': 'Requested loan exceeds approved limit',
            'credit_score': score,
        }

    emi = calculate_emi(Decimal(loan_amount), Decimal(corrected_rate), int(tenure))
    return {
        'customer_id': customer.id,
        'approval': approved,
        'interest_rate': float(rate),
        'corrected_interest_rate': float(corrected_rate),
        'tenure': tenure,
        'monthly_installment': float(emi),
        'credit_score': score,
    }


class CheckEligibilityView(APIView):
    def post(self, request):
        s = CheckEligibilitySerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data
        customer = get_object_or_404(Customer, id=data['customer_id'])
        result = evaluate_eligibility_for(customer, data['loan_amount'], data['interest_rate'], data['tenure'])
        return Response(result, status=status.HTTP_200_OK)


class CreateLoanView(APIView):
    def post(self, request):
        s = CreateLoanSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data
        customer = get_object_or_404(Customer, id=data['customer_id'])
        result = evaluate_eligibility_for(customer, data['loan_amount'], data['interest_rate'], data['tenure'])
        if not result.get('approval'):
            return Response({
                'loan_id': None,
                'customer_id': data['customer_id'],
                'loan_approved': False,
                'message': result.get('reason', 'Not eligible'),
                'monthly_installment': result.get('monthly_installment')
            }, status=status.HTTP_200_OK)
        emi = Decimal(result['monthly_installment'])
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=data['loan_amount'],
            tenure=data['tenure'],
            interest_rate=data['interest_rate'],
            monthly_repayment=emi,
        )
        # set end_date
        loan.end_date = date.today() + timedelta(days=30 * loan.tenure)
        loan.save()
        # update customer current_debt
        customer.current_debt = sum([l.loan_amount for l in customer.loans.filter(status='active')])
        customer.save()
        return Response({
            'loan_id': loan.id,
            'customer_id': customer.id,
            'loan_approved': True,
            'message': 'Loan approved',
            'monthly_installment': float(emi),
        }, status=status.HTTP_201_CREATED)

class ViewLoan(APIView):
    def get(self, request, loan_id):
        loan = get_object_or_404(Loan, id=loan_id)
        data = LoanSerializer(loan).data
        customer = loan.customer
        data['customer'] = {
            'id': customer.id,
            'first_name': customer.first_name,
            'last_name': customer.last_name,
            'phone_number': customer.phone_number,
            'age': customer.age,
        }
        return Response(data)


class ViewLoansByCustomer(APIView):
    def get(self, request, customer_id):
        customer = get_object_or_404(Customer, id=customer_id)
        loans = customer.loans.filter(status='active')
        out = []
        for l in loans:
            repayments_left = l.tenure  # simple assumption
            out.append({
                'loan_id': l.id,
                'loan_amount': float(l.loan_amount),
                'interest_rate': float(l.interest_rate),
                'monthly_installment': float(l.monthly_repayment),
                'repayments_left': repayments_left,
            })
        return Response(out)
