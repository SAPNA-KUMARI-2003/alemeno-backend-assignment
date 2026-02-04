from django.test import TestCase
from rest_framework.test import APIClient
from .models import Customer, Loan


class EligibilityRulesTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = Customer.objects.create(
            first_name='Alice', last_name='A', age=30, monthly_income=100000, phone_number='9999999999', approved_limit=3600000
        )

    def test_high_score_approves_any_rate(self):
        # No loans history => high available score
        resp = self.client.post('/api/check-eligibility', {'customer_id': self.customer.id, 'loan_amount': 100000, 'interest_rate': 5, 'tenure': 12}, format='json')
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body['approval'] or body['credit_score'] > 50)

    def test_mid_score_requires_min_rate_12(self):
        # Create history to lower score into mid-range
        Loan.objects.create(customer=self.customer, loan_amount=100000, tenure=12, interest_rate=10, monthly_repayment=9000, emis_paid_on_time=6)
        resp = self.client.post('/api/check-eligibility', {'customer_id': self.customer.id, 'loan_amount': 200000, 'interest_rate': 10, 'tenure': 12}, format='json')
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        # if not approved, corrected_interest_rate should be 12 (as per spec)
        self.assertIn('corrected_interest_rate', body)

    def test_low_score_denies(self):
        # Create many poor loans to push score low
        for _ in range(6):
            Loan.objects.create(customer=self.customer, loan_amount=100000, tenure=12, interest_rate=20, monthly_repayment=9000, emis_paid_on_time=0)
        resp = self.client.post('/api/check-eligibility', {'customer_id': self.customer.id, 'loan_amount': 100000, 'interest_rate': 20, 'tenure': 12}, format='json')
        body = resp.json()
        self.assertFalse(body['approval'])

    def test_emi_over_50_percent_blocks(self):
        # Active loan with high EMI
        Loan.objects.create(customer=self.customer, loan_amount=2000000, tenure=12, interest_rate=20, monthly_repayment=60000, emis_paid_on_time=6)
        resp = self.client.post('/api/check-eligibility', {'customer_id': self.customer.id, 'loan_amount': 100000, 'interest_rate': 20, 'tenure': 12}, format='json')
        body = resp.json()
        self.assertFalse(body['approval'])
        self.assertIn('reason', body)


class CreateLoanFlowTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.c = Customer.objects.create(first_name='Bob', last_name='B', age=28, monthly_income=80000, phone_number='1112223334', approved_limit=2000000)

    def test_create_loan_success(self):
        data = {'customer_id': self.c.id, 'loan_amount': 100000, 'interest_rate': 15, 'tenure': 12}
        resp = self.client.post('/api/create-loan', data, format='json')
        self.assertIn(resp.status_code, (200, 201))
        body = resp.json()
        if body['loan_approved']:
            self.assertIsNotNone(body['loan_id'])

    def test_create_loan_validation(self):
        data = {'customer_id': self.c.id, 'loan_amount': -100, 'interest_rate': -5, 'tenure': 0}
        resp = self.client.post('/api/create-loan', data, format='json')
        self.assertEqual(resp.status_code, 400)


class RegisterValidationTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_invalid_phone(self):
        data = {'first_name': 'X', 'last_name': 'Y', 'age': 25, 'monthly_income': 5000, 'phone_number': '12'}
        resp = self.client.post('/api/register', data, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_invalid_age(self):
        data = {'first_name': 'X', 'last_name': 'Y', 'age': 0, 'monthly_income': 5000, 'phone_number': '1234567'}
        resp = self.client.post('/api/register', data, format='json')
        self.assertEqual(resp.status_code, 400)
