from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404


from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Profile,
)
from .serializers import (
    UserSerializer,
    ProfileSerializer,
)


# ============================================
# AUTHENTICATION VIEWS
# ============================================

class UserCreateView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        user_serializer = self.get_serializer(data=request.data)
        if not user_serializer.is_valid():
            return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = user_serializer.save()

        profile_data = {
            "user": user.id,
            "phone_number": request.data.get("phone_number", ""),
            "avatar": request.FILES.get("avatar"),
        }

        profile_serializer = ProfileSerializer(data=profile_data)
        if not profile_serializer.is_valid():
            user.delete()
            return Response(profile_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        profile_serializer.save()

        return Response(
            {"user": user_serializer.data, "profile": profile_serializer.data},
            status=status.HTTP_201_CREATED,
        )


class UserLoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        login(request, user)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key}, status=status.HTTP_200_OK)


class ProfileDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        profile = get_object_or_404(Profile, user=user)
        return Response(
            {"user": UserSerializer(user).data, "profile": ProfileSerializer(profile).data},
            status=status.HTTP_200_OK,
        )

    def put(self, request, *args, **kwargs):
        user = request.user
        profile = get_object_or_404(Profile, user=user)

        user_data = {
            "first_name": request.data.get("user[first_name]", user.first_name),
            "last_name": request.data.get("user[last_name]", user.last_name),
            "email": request.data.get("user[email]", user.email),
        }

        profile_data = {
            "phone_number": request.data.get("profile[phone_number]", profile.phone_number),
        }

        if "profile[avatar]" in request.FILES:
            profile_data["avatar"] = request.FILES["profile[avatar]"]
        elif request.data.get("profile[avatar]") == "":
            if profile.avatar:
                profile.avatar.delete(save=False)
                profile.avatar = None
                profile.save(update_fields=["avatar"])

        user_serializer = UserSerializer(user, data=user_data, partial=True)
        profile_serializer = ProfileSerializer(profile, data=profile_data, partial=True)

        if user_serializer.is_valid() and profile_serializer.is_valid():
            user_serializer.save()
            profile_serializer.save()
            return Response(
                {"user": user_serializer.data, "profile": profile_serializer.data},
                status=status.HTTP_200_OK,
            )

        return Response(
            {"user_errors": user_serializer.errors, "profile_errors": profile_serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

