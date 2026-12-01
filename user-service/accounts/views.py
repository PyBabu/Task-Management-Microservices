from django.contrib.auth.models import User
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import permission_classes
from rest_framework.permissions import IsAuthenticated

@api_view(['POST'])
def register_user(request):

    name = request.data.get('name')
    email = request.data.get('email')
    password = request.data.get('password')

    if not name or not email or not password:
        return Response(
            {"error": "All fields are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=email).exists():
        return Response(
            {"error": "Email already registered"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
        first_name=name
    )

    return Response(
        {
            "message": "User registered successfully",
            "user_id": user.id,
            "name": user.first_name,
            "email": user.email
        },
        status=status.HTTP_201_CREATED
    )

@api_view(['POST'])
def login_user(request):

    email = request.data.get('email')
    password = request.data.get('password')

    user = User.objects.filter(username=email).first()

    if user is None or not user.check_password(password):
        return Response(
            {"error": "Invalid email or password"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)

    return Response({
        "message": "Login successful",
        "refresh": str(refresh),
        "access": str(refresh.access_token)
    })

# JWT 

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):

    user = request.user

    return Response({
        "user_id": user.id,
        "name": user.first_name,
        "email": user.email
    })

@api_view(['GET'])
def health_check(request):
    return Response({
        "service": "User Service",
        "status": "running"
    })