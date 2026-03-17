from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "username",
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "role",
        "is_active",
    )

    search_fields = ("username", "email", "phone_number")

    list_filter = ("role", "is_active")