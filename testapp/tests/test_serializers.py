from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'subtract'
        }
        self.calculation = Calculation.objects.create(
            num1=10.5,
            num2=5.2,
            operation='subtract',
            result=5.3
        )

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        self.assertTrue(serializer.is_valid())

    def test_serializer_invalid_data(self):
        invalid_data = {
            'num1': 10.5,
            'num2': 0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Cannot divide by zero.", serializer.errors['non_field_errors'])

    def test_serializer_create(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        serializer.is_valid(raise_exception=True)
        calculation = serializer.save()

        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.2)
        self.assertEqual(calculation.operation, 'subtract')
        self.assertIsNotNone(calculation.result)
        self.assertIsNotNone(calculation.timestamp)

    def test_serializer_read_only_fields(self):
        serializer = CalculationSerializer(self.calculation)
        self.assertEqual(set(serializer.fields.keys()), {'id', 'num1', 'num2', 'operation', 'result', 'timestamp'})
        self.assertTrue(serializer.fields['id'].read_only)
        self.assertTrue(serializer.fields['result'].read_only)
        self.assertTrue(serializer.fields['timestamp'].read_only)