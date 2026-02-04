from celery import shared_task
import pandas as pd
from django.conf import settings
from .models import Customer, Loan
from decimal import Decimal
from datetime import datetime, timedelta


@shared_task
def ingest_customers_from_excel(path='customer_data.xlsx'):
    df = pd.read_excel(path)
    # Normalize column names: 'Customer ID' -> 'customer_id'
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
    for _, row in df.iterrows():
        monthly = Decimal(row.get('monthly_salary') or row.get('monthly_income') or 0)
        approved = Decimal(36) * monthly
        # rounding to nearest 100000 (nearest lakh)
        approved = (approved / Decimal(100000)).quantize(Decimal('1')) * Decimal(100000)
        cust_id = int(row.get('customer_id') or row.get('customer_id') if 'customer_id' in row.index else None)
        if cust_id is None:
            continue
        Customer.objects.update_or_create(
            id=cust_id,
            defaults={
                'first_name': row.get('first_name', ''),
                'last_name': row.get('last_name', ''),
                'age': int(row.get('age') or 0),
                'phone_number': str(row.get('phone_number', '')),
                'monthly_income': monthly,
                'approved_limit': approved,
            }
        )


@shared_task
def ingest_loans_from_excel(path='loan_data.xlsx'):
    df = pd.read_excel(path)
    # Normalize column names
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
    for _, row in df.iterrows():
        customer_id = int(row.get('customer_id') or row.get('customer_id') if 'customer_id' in row.index else 0)
        customer = Customer.objects.filter(id=customer_id).first()
        if not customer:
            continue
        loan_amount = Decimal(row.get('loan_amount') or 0)
        tenure = int(row.get('tenure') or 0)
        rate = Decimal(row.get('interest_rate') or 0)
        emi = Decimal(row.get('monthly_repayment') or row.get('monthly_repayment') if 'monthly_repayment' in row.index else (row.get('emi') or 0))
        start = row.get('start_date')
        end = row.get('end_date')
        # If start is missing/NaN, use today's date to satisfy non-null constraint
        if pd.isna(start):
            from django.utils import timezone
            start = timezone.now().date()
        Loan.objects.update_or_create(
            id=int(row.get('loan_id') or row.get('loan_id') if 'loan_id' in row.index else None),
            defaults={
                'customer': customer,
                'loan_amount': loan_amount,
                'tenure': tenure,
                'interest_rate': rate,
                'monthly_repayment': emi,
                'emis_paid_on_time': int(row.get('emis_paid_on_time') or row.get('emis_paid_on_time') if 'emis_paid_on_time' in row.index else 0),
                'start_date': start,
                'end_date': end if not pd.isna(end) else None,
            }
        )
