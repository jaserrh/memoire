from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    Profile,

)

# =========================
# USER & PROFILE (AS-IS)
# =========================

admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_active",
        "date_joined",
    )
    search_fields = ("id", "username", "email", "first_name", "last_name")
    ordering = ("id",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "phone_number",
        "avatar",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "user__username",
        "user__email",
        "phone_number",
    )
    list_filter = ("created_at", "updated_at")
    raw_id_fields = ("user",)

