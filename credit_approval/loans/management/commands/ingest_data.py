from django.core.management.base import BaseCommand
from loans.tasks import ingest_customers_from_excel, ingest_loans_from_excel

class Command(BaseCommand):
    help = 'Ingest initial customer and loan data'

    def handle(self, *args, **options):
        self.stdout.write('Triggering ingestion tasks...')
        ingest_customers_from_excel.delay('customer_data.xlsx')
        ingest_loans_from_excel.delay('loan_data.xlsx')
        self.stdout.write('Tasks dispatched to Celery worker.')
