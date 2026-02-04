import os
import sys
import pytest

# Ensure repo root is on path
ROOT = os.path.abspath(os.path.dirname(__file__))
# Ensure repo root is on sys.path
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
# Also ensure the inner project package folder is on sys.path so 'credit_approval.settings' is importable
PROJECT_PKG = os.path.join(ROOT, 'credit_approval')
if PROJECT_PKG not in sys.path:
    sys.path.insert(0, PROJECT_PKG)

os.environ.setdefault('USE_SQLITE', '1')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'credit_approval.settings')

# Run pytest programmatically
args = sys.argv[1:] or ['-q']
print('Running pytest with args:', args)
print('sys.path[0:3]=', sys.path[0:3])
exit_code = pytest.main(args)
raise SystemExit(exit_code)
