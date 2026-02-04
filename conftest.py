import os
import sys

# Ensure project root is on sys.path so imports like 'loans' resolve when pytest runs from repo root
ROOT = os.path.abspath(os.path.dirname(__file__))
# ensure inner project package is on path (the 'loans' app lives under the credit_approval package)
# ensure repo root (parent of the 'credit_approval' package) is on sys.path
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Use sqlite for pytest by default to avoid needing Postgres in CI for quick runs
os.environ.setdefault('USE_SQLITE', '1')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'credit_approval.settings')
