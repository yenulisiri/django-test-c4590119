import json
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')

    def test_get_endpoint(self):
        """Test GET request to the calculate endpoint."""
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'current_result': 0.0})

    def test_post_addition_success(self):
        """TC001: Successfully add two positive floating-point numbers"""
        data = {'num1': 2.5, 'num2': 3.7, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 6.2)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, 6.2)

    def test_post_addition_positive_negative_success(self):
        """TC002: Successfully add a positive and a negative floating-point number"""
        data = {'num1': 5.0, 'num2': -2.5, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 2.5)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, 2.5)

    def test_post_addition_invalid_input(self):
        """TC003: Reject addition with a non-numeric input"""
        data = {'num1': 3.14, 'num2': 'abc', 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_addition_overflow(self):
        """TC004: Reject addition when result exceeds max limit"""
        data = {'num1': 1.7976931348623157E+308, 'num2': 1.0E+300, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) # Or 500 Internal Server Error, depending on how overflow is handled
        self.assertIn('error', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_subtraction_success_positive(self):
        """TC001: Successful Subtraction of Two Positive Floats"""
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, 5.3)

    def test_post_subtraction_success_negative(self):
        """TC002: Successful Subtraction of Two Negative Floats"""
        data = {'num1': -5.0, 'num2': -10.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, 5.0)

    def test_post_subtraction_invalid_input(self):
        """TC003: Rejection of Non-Numeric Input"""
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_subtraction_overflow(self):
        """TC004: Rejection Due To Overflow"""
        data = {'num1': 1.0e308, 'num2': -1.0e308, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) # Or 500 Internal Server Error, depending on how overflow is handled
        self.assertIn('error', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_multiplication_success(self):
        """TC001: Multiply two positive floating-point numbers and persist the result"""
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, 10.0)

    def test_post_multiplication_positive_negative_success(self):
        """TC002: Multiply a positive and a negative floating-point number"""
        data = {'num1': 3.0, 'num2': -2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -6.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, -6.0)

    def test_post_multiplication_invalid_input(self):
        """TC003: Reject multiplication if either input is non-numeric"""
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_multiplication_null_input(self):
        """TC004: Reject multiplication if either input is null (sending empty string)"""
        data = {'num1': '', 'num2': 2.0, 'operation': 'multiply'}  # Simulate null input using an empty string
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_division_success(self):
        """TC001: Calculate and Persist Valid Quotient"""
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, 5.0)

    def test_post_division_negative_success(self):
        """TC002: Calculate Quotient with Negative Numbers"""
        data = {'num1': -10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.result, -5.0)

    def test_post_division_by_zero(self):
        """TC003: Reject Division by Zero"""
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Cannot divide by zero.')

        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_division_invalid_input(self):
        """TC004: Reject Invalid Input Data Types"""
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

    def test_maintain_current_result(self):
        """TC001: Store and Retrieve Calculation Result
           TC002: Update Calculation Result with Subsequent Operation
        """
        data = {'num1': 10, 'num2': 5, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 15)

        data = {'num1': 15, 'num2': 3, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 45)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 45)

    def test_reject_invalid_operation(self):
        """TC003: Reject Calculation with Invalid Operation"""
        data = {'num1': 10, 'num2': 5, 'operation': 'invalid'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Invalid operation.")

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 0.0)  # Assuming initial value is 0.0

    def test_handle_division_by_zero_maintain_result(self):
        """TC004: Handle Division by Zero"""
        data = {'num1': 10, 'num2': 2, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 12)

        data = {'num1': 10, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Cannot divide by zero.")

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 12)

    def test_clear_calculator_state(self):
        """TC001: Reset calculator state to zero
           TC002: Clear function resets result after multiple operations
        """
        data = {'num1': 5.0, 'num2': 0.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        data = {'num1': 5.0, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 10.0)

        delete_response = self.client.delete(self.calculate_url)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 0.0)

    def test_division_by_zero_rejection_fr7(self):
        """TC003: Division by Zero Rejection"""
        data = {'num1': 10, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Cannot divide by zero.")

    def test_invalid_operation_rejection_fr7(self):
        """TC004: Invalid Operation Rejection"""
        data = {'num1': 5, 'num2': 3, 'operation': 'SquareRoot'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Invalid operation.")

    def test_post_valid_addition_fr9(self):
        """TC001: Execute Addition Operation"""
        data = {'num1': 5, 'num2': 3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        expected_result = 8.0  # Result is float
        self.assertEqual(response.data['result'], expected_result)

    def test_post_valid_subtraction_negative_numbers_fr9(self):
        """TC002: Execute Subtraction Operation with Negative Numbers"""
        data = {'num1': -5, 'num2': -3, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        expected_result = -2.0  # Result is float
        self.assertEqual(response.data['result'], expected_result)

    def test_post_division_by_zero_fr9(self):
        """TC003: Reject Division by Zero"""
        data = {'num1': 10, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Cannot divide by zero.")

    def test_post_invalid_operation_type_fr9(self):
        """TC004: Reject Invalid Operation Type"""
        data = {'num1': 5, 'num2': 3, 'operation': 'invalid'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Invalid operation.")