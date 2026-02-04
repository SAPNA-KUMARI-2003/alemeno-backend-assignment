from rest_framework import serializers
from .models import Customer, Loan


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'first_name', 'last_name', 'age', 'monthly_income', 'approved_limit', 'phone_number']


class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    age = serializers.IntegerField()
    monthly_income = serializers.DecimalField(max_digits=12, decimal_places=2)
    phone_number = serializers.CharField()

    def validate_age(self, value):
        if value <= 0:
            raise serializers.ValidationError('Age must be positive')
        return value

    def validate_monthly_income(self, value):
        if value <= 0:
            raise serializers.ValidationError('monthly_income must be positive')
        return value

    def validate_phone_number(self, value):
        digits = ''.join([c for c in value if c.isdigit()])
        if len(digits) < 7:
            raise serializers.ValidationError('phone_number seems invalid')
        return value


class CheckEligibilitySerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure = serializers.IntegerField()

    def validate_loan_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('loan_amount must be positive')
        return value

    def validate_interest_rate(self, value):
        if value < 0:
            raise serializers.ValidationError('interest_rate cannot be negative')
        return value

    def validate_tenure(self, value):
        if value <= 0:
            raise serializers.ValidationError('tenure must be positive (months)')
        return value


class LoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = ['id', 'customer', 'loan_amount', 'interest_rate', 'tenure', 'monthly_repayment', 'emis_paid_on_time', 'start_date', 'end_date', 'status']


class CreateLoanSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure = serializers.IntegerField()

    def validate(self, data):
        if data['loan_amount'] <= 0:
            raise serializers.ValidationError({'loan_amount': 'must be positive'})
        if data['interest_rate'] < 0:
            raise serializers.ValidationError({'interest_rate': 'cannot be negative'})
        if data['tenure'] <= 0:
            raise serializers.ValidationError({'tenure': 'must be positive (months)'})
        return data
