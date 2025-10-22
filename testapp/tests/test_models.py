from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_model_creation(self):
        """Test creating a Calculation model instance."""
        calculation = Calculation.objects.create(
            num1=10.5,
            num2=5.2,
            operation='subtract',
            result=5.3
        )
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.2)
        self.assertEqual(calculation.operation, 'subtract')
        self.assertEqual(calculation.result, 5.3)
        self.assertIsNotNone(calculation.timestamp)

    def test_calculation_model_str_method(self):
        """Test the __str__ method of the Calculation model."""
        calculation = Calculation.objects.create(
            num1=10.5,
            num2=5.2,
            operation='subtract',
            result=5.3
        )
        expected_string = "10.5 subtract 5.2 = 5.3"
        self.assertEqual(str(calculation), expected_string)