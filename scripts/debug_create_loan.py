import os
os.environ.setdefault('USE_SQLITE','1')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','credit_approval.settings')
import django
django.setup()
from rest_framework.test import APIClient
from loans.models import Customer, Loan

c = Customer.objects.create(first_name='X', last_name='Y', age=30, monthly_income=50000, phone_number='1', approved_limit=500000)
Loan.objects.create(customer=c, loan_amount=200000, tenure=12, interest_rate=20, monthly_repayment=30000, emis_paid_on_time=6, status='active')
client = APIClient()
resp = client.post('/api/create-loan', {'customer_id': c.id, 'loan_amount': 100000, 'interest_rate': 20, 'tenure': 12}, format='json')
print('status', resp.status_code)
print('content', resp.content)
print('data', getattr(resp, 'data', None))
