from django.test import TestCase
from rest_framework.test import APIClient
from .models import Customer, Loan
from .tasks import ingest_customers_from_excel, ingest_loans_from_excel


class RoundingAndIngestTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_approved_limit_rounding(self):
        # monthly_income 10000 -> 36*10000 = 360000 -> nearest lakh = 400000
        resp = self.client.post('/api/register', {'first_name': 'R', 'last_name': 'T', 'age': 30, 'monthly_income': 10000, 'phone_number': '1234567'}, format='json')
        self.assertEqual(resp.status_code, 201)
        body = resp.json()
        # API returns Decimal-as-string; compare numerically
        self.assertAlmostEqual(float(body['approved_limit']), 400000.0, places=2)

    def test_data_ingestion_creates_records(self):
        # Run ingestion tasks synchronously; using provided sample files
        ingest_customers_from_excel('customer_data.xlsx')
        ingest_loans_from_excel('loan_data.xlsx')
        self.assertGreater(Customer.objects.count(), 0, 'No customers ingested')
        self.assertGreater(Loan.objects.count(), 0, 'No loans ingested')


class CreditSlabEdgeTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        # customer with a moderate approved_limit
        self.c = Customer.objects.create(first_name='Edge', last_name='Case', age=40, monthly_income=50000, phone_number='9999999999', approved_limit=500000)

    def create_bad_loans(self, count, amount_per_loan=50000):
        for _ in range(count):
            # omit start_date to allow default
            Loan.objects.create(customer=self.c, loan_amount=amount_per_loan, tenure=12, interest_rate=20, monthly_repayment=4000, emis_paid_on_time=0, status='active')

    def test_mid_slab_interest_correction(self):
        # create 4 bad loans which should lower score into mid-slab (between 30 and 50)
        self.create_bad_loans(4)
        resp = self.client.post('/api/check-eligibility', {'customer_id': self.c.id, 'loan_amount': 100000, 'interest_rate': 10, 'tenure': 12}, format='json')
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        # should not approve at 10% for mid-slab; corrected_interest_rate should be 12.0
        self.assertIn('corrected_interest_rate', body)
        self.assertEqual(body['corrected_interest_rate'], 12.0)

    def test_sum_current_loans_exceed_limit_sets_score_zero(self):
        # create loans that exceed approved_limit
        self.create_bad_loans(20, amount_per_loan=50000)
        resp = self.client.post('/api/check-eligibility', {'customer_id': self.c.id, 'loan_amount': 100000, 'interest_rate': 20, 'tenure': 12}, format='json')
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        # as per spec, if sum current loans > approved_limit, credit score should be 0 and approval false
        self.assertEqual(body.get('credit_score', -1), 0)
        self.assertFalse(body['approval'])

    def test_create_loan_blocked_when_emi_over_50_percent(self):
        # create single active loan with high EMI > 50% monthly_income (monthly_income 50000)
        Loan.objects.create(customer=self.c, loan_amount=200000, tenure=12, interest_rate=20, monthly_repayment=30000, emis_paid_on_time=6, status='active')
        resp = self.client.post('/api/create-loan', {'customer_id': self.c.id, 'loan_amount': 100000, 'interest_rate': 20, 'tenure': 12}, format='json')
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertFalse(body['loan_approved'])
        self.assertIsNone(body['loan_id'])
