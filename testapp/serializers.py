from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result', 'timestamp']
        read_only_fields = ['id', 'result', 'timestamp']

    def validate(self, data):
        operation = data.get('operation')
        num2 = data.get('num2')

        if operation == 'divide' and num2 == 0:
            raise serializers.ValidationError("Cannot divide by zero.")
        return data