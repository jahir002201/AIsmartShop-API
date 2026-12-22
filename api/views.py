from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status


@api_view(['GET'])
@permission_classes([AllowAny])
def root_view(request):
    return Response(
        {
            "success": True,
            "message": "Welcome to the AI Smart Shop API!",
            "data": {
                "status": "running"
            }
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    return Response(
        {
            "success": True,
            "message": "AI Smart Shop API is running successfully!",
            "data": {
                "status": "healthy"
            }
        },
        status=status.HTTP_200_OK
    )
