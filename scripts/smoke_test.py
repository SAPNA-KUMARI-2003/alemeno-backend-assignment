from django.test import Client
import json

c = Client()
print('Starting smoke tests')

# Register
reg_body = {'first_name': 'Smoke', 'last_name': 'Test', 'age': 30, 'phone_number': '9876500001', 'monthly_income': 50000}
reg = c.post('/api/register', data=json.dumps(reg_body), content_type='application/json')
print('REGISTER:', reg.status_code)
print(reg.json())

# Extract customer id (some endpoints return 'customer_id')
resp_json = reg.json()
cust_id = resp_json.get('id') or resp_json.get('customer_id')

# Check eligibility
elig_body = {'customer_id': cust_id, 'loan_amount': 200000, 'tenure': 12, 'interest_rate': 12}
elig = c.post('/api/check-eligibility', data=json.dumps(elig_body), content_type='application/json')
print('ELIGIBILITY:', elig.status_code)
try:
    print(elig.json())
except Exception as e:
    print('ELIGIBILITY response not JSON:', elig.content)

# Create loan if approved
try:
    elig_json = elig.json()
except Exception:
    elig_json = {}

if elig_json.get('status') == 'approved' or elig_json.get('approval') == True:
    create = c.post('/api/create-loan', data=json.dumps(elig_body), content_type='application/json')
    print('CREATE:', create.status_code)
    try:
        print(create.json())
    except Exception:
        print('CREATE response not JSON:', create.content)
else:
    print('CREATE: skipped (not approved)')

# View loans
view = c.get(f'/api/view-loans/{cust_id}')
print('VIEW_LOANS:', view.status_code)
try:
    print(view.json())
except Exception:
    print('VIEW response not JSON or not found:', view.content)

print('Smoke tests finished')
