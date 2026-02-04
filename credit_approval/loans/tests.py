from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from .models import Customer


class RegistrationTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register(self):
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'age': 30,
            'monthly_income': 50000,
            'phone_number': '1234567890'
        }
        resp = self.client.post('/api/register', data, format='json')
        self.assertEqual(resp.status_code, 201)
        body = resp.json()
        self.assertIn('customer_id', body)
        c = Customer.objects.get(id=body['customer_id'])
        self.assertEqual(c.first_name, 'John')


class EligibilityTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.c = Customer.objects.create(first_name='T', last_name='T', age=40, monthly_income=100000, phone_number='1', approved_limit=3600000)

    def test_check_eligibility(self):
        data = {'customer_id': self.c.id, 'loan_amount': 100000, 'interest_rate': 15, 'tenure': 12}
        resp = self.client.post('/api/check-eligibility', data, format='json')
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertIn('approval', body)
