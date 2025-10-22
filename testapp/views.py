from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    current_result = 0.0

    def get(self, request):
        return Response({'current_result': self.current_result})

    def post(self, request):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']
            result = None

            try:
                if operation == 'add':
                    result = num1 + num2
                elif operation == 'subtract':
                    result = num1 - num2
                elif operation == 'multiply':
                    result = num1 * num2
                elif operation == 'divide':
                    if num2 == 0:
                        return Response({"error": "Cannot divide by zero."}, status=status.HTTP_400_BAD_REQUEST)
                    result = num1 / num2
                else:
                    return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

                serializer.validated_data['result'] = result
                self.current_result = result
                serializer.save(result=result)

                return Response({
                    'num1': num1,
                    'num2': num2,
                    'operation': operation,
                    'result': result
                }, status=status.HTTP_201_CREATED)

            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        self.current_result = 0.0
        return Response({'message': 'Calculator cleared.'}, status=status.HTTP_204_NO_CONTENT)