from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .serializers.register_serializer import RegisterSerializer
from .serializers.login_serializer import LoginSerializer
from .serializers.profile_serializer import ProfileSerializer
from .serializers.change_password_serializer import ChangePasswordSerializer
from accounts.models import Address
from .serializers.address_serializer import AddressSerializer
from django.db import transaction


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        tokens = serializer.validated_data['tokens']

        return Response(
            {
                'success': True,
                'message': 'Login successful.',
                'data': {
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'role': user.role,
                    },
                    'tokens': tokens,
                },
            },
            status=status.HTTP_200_OK,
        )


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        return Response({
            'success': True,
            'message': 'Profile fetched successfully.',
            'data': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
            }
        }, status=status.HTTP_200_OK)



class ProfileUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        serializer = ProfileSerializer(
            request.user,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                'success': True,
                'message': 'Profile updated successfully.',
                'data': serializer.data,
            },
            status=status.HTTP_200_OK,
        )



class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )

        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])

        return Response(
            {
                'success': True,
                'message': 'Password changed successfully.',
                'data': None,
            },
            status=status.HTTP_200_OK,
        )



class AddressListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        addresses = Address.objects.filter(user=request.user)
        serializer = AddressSerializer(addresses, many=True)

        return Response(
            {
                'success': True,
                'message': 'Addresses fetched successfully.',
                'data': serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    
    @transaction.atomic
    def post(self, request):
        serializer = AddressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_addresses = Address.objects.filter(user=request.user)

        is_first_address = not user_addresses.exists()
        make_default = (
            serializer.validated_data.get('is_default', False)
            or is_first_address
        )

        if make_default:
            user_addresses.update(is_default=False)

        address = serializer.save(
            user=request.user,
            is_default=make_default
        )

        return Response(
            {
                'success': True,
                'message': 'Address created successfully.',
                'data': AddressSerializer(address).data,
            },
            status=status.HTTP_201_CREATED,
        )



class AddressDetailView(APIView):
    permission_classes = [IsAuthenticated]

    
    @transaction.atomic
    def delete(self, request, address_id):
        try:
            address = Address.objects.get(
                id=address_id,
                user=request.user
            )
        except Address.DoesNotExist:
            return Response(
                {
                    'success': False,
                    'message': 'Address not found.',
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        was_default = address.is_default

        address.delete()

        if was_default:
            next_address = Address.objects.filter(
                user=request.user
            ).order_by('-created_at').first()

            if next_address:
                next_address.is_default = True
                next_address.save(update_fields=['is_default'])

        return Response(
            {
                'success': True,
                'message': 'Address deleted successfully.',
                'data': None,
            },
            status=status.HTTP_200_OK,
        )



    
    @transaction.atomic
    def patch(self, request, address_id):
        try:
            address = Address.objects.get(
                id=address_id,
                user=request.user
            )
        except Address.DoesNotExist:
            return Response(
                {
                    'success': False,
                    'message': 'Address not found.',
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AddressSerializer(
            address,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)

        new_default = serializer.validated_data.get(
            'is_default',
            address.is_default
        )

        if new_default:
            Address.objects.filter(
                user=request.user
            ).exclude(
                id=address.id
            ).update(is_default=False)

        elif address.is_default:
            another_address = Address.objects.filter(
                user=request.user
            ).exclude(
                id=address.id
            ).first()

            if another_address:
                another_address.is_default = True
                another_address.save(update_fields=['is_default'])
            else:
                return Response(
                    {
                        'success': False,
                        'message': 'At least one default address is required.',
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer.save()

        return Response(
            {
                'success': True,
                'message': 'Address updated successfully.',
                'data': serializer.data,
            },
            status=status.HTTP_200_OK,
        )
