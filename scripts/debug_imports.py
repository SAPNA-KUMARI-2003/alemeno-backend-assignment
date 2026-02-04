import sys, os
ROOT = os.path.abspath('.')
print('PWD', ROOT)
print('sys.path[0]', sys.path[0])
try:
    import credit_approval
    print('import credit_approval succeeded:', getattr(credit_approval, '__file__', getattr(credit_approval, '__path__', 'package')))
except Exception as e:
    print('import credit_approval failed:', e)
try:
    import credit_approval.settings
    print('import credit_approval.settings succeeded')
except Exception as e:
    print('import credit_approval.settings failed:', e)
try:
    import credit_approval.credit_approval.settings as s
    print('import credit_approval.credit_approval.settings succeeded')
except Exception as e:
    print('import credit_approval.credit_approval.settings failed:', e)
