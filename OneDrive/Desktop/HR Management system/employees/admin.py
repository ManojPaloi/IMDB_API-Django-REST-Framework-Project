from django.contrib import admin
from .models import Employee
from django.utils.html import format_html

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    # 1. List View Customization (What you see in the table)
    list_display = ('show_avatar', 'employee_id', 'full_name', 'designation', 'department', 'mobile_no')
    list_filter = ('department', 'designation', 'section', 'gender')
    search_fields = ('employee_id', 'first_name', 'surname_name', 'mobile_no', 'email')
    ordering = ('-created_at',)
    
    # 2. Detail View Organization (Matching your screenshots)
    fieldsets = (
        ('REQUIRED DETAIL', {
            'fields': ('employee_id', 'section', 'designation', 'grade', 'department')
        }),
        ('GENERAL DETAIL', {
            'fields': (
                ('first_name', 'middle_name', 'surname_name'),
                ('image', 'gender'),
                ('email', 'mobile_no'),
                ('pan_card_number', 'aadhar_card_number'),
            )
        }),
        ('BANK DETAILS', {
            'classes': ('collapse',), # Optional: Hides this section until clicked
            'fields': (
                ('bank_name', 'bank_account_number'),
                ('account_type', 'branch_name', 'ifsc_code'),
            )
        }),
        ('PAYMENT DETAIL', {
            'fields': (('basic_pay', 'level'),)
        }),
    )

    # 3. Helper Functions
    def full_name(self, obj):
        if obj.middle_name:
            return f"{obj.first_name} {obj.middle_name} {obj.surname_name}"
        return f"{obj.first_name} {obj.surname_name}"
    full_name.short_description = 'Name'

    def show_avatar(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover;" />', obj.image.url)
        return format_html('<i class="fa fa-user" style="font-size: 24px; color: #ccc;"></i>')
    show_avatar.short_description = 'Photo'

    # Optimization: Pre-fetch foreign keys to make the admin panel fast
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('section', 'designation', 'grade', 'department', 'level')