from django.contrib import admin
from .models import Salary

@admin.register(Salary)
class SalaryAdmin(admin.ModelAdmin):
    # 1. Columns shown in the list view
    list_display = (
        'employee', 
        'month', 
        'year', 
        'basic_pay', 
        'total_earnings', 
        'total_deductions', 
        'net_salary',
        'processed_date'
    )
    
    # 2. Filters on the right sidebar
    list_filter = ('year', 'month', 'employee__department', 'employee__section')
    
    # 3. Search functionality
    search_fields = ('employee__first_name', 'employee__surname_name', 'employee__employee_id')
    
    # 4. Calculated and system fields must be Read-Only
    readonly_fields = ('processed_date', 'total_earnings', 'total_deductions', 'loan_savings', 'net_salary')
    
    # 5. Professional Grouping of all fields (Fieldsets)
    fieldsets = (
        ('Reference Info', {
            'fields': ('employee', 'month', 'year', 'processed_date')
        }),
        ('Base Pay & Statutory', {
            'fields': ('basic_pay', 'professional_tax')
        }),
        ('Earnings / Allowances', {
            'classes': ('collapse',), # Makes this section toggleable
            'fields': (
                'hra', 'da', 'medical', 'night_guard', 
                'special_pay', 'authority_allowance', 
                'others_all', 'dep_all', 'arrear_da'
            )
        }),
        ('Deductions', {
            'classes': ('collapse',),
            'fields': (
                'income_tax', 'gpf', 'hr', 'gsli', 
                'cpf_loan_recovery', 'cpf', 'gis', 
                'cgis', 'gpf_arr', 'aisgis', 'others_deduct',
                'gisi87', 'giss87'
            )
        }),
        ('Loans & Advances', {
            'classes': ('collapse',),
            'fields': (
                'cpf_loan', 'hbl_const', 'hbl_add', 
                'hbl_rep', 'festival_adv', 'computer_loan', 'gp_loan'
            )
        }),
        ('Dynamic / Fallback Data', {
            'classes': ('collapse',),
            'fields': ('payment_breakdown',),
            'description': 'Stores JSON data for any Payment Heads that do not have a dedicated explicit column.'
        }),
        ('Final Totals', {
            'fields': ('total_earnings', 'total_deductions', 'loan_savings', 'net_salary'),
        }),
    )

    # Optional: Action to export selected salaries as CSV (Handy for accounts)
    actions = ['export_to_csv']

    def export_to_csv(self, request, queryset):
        import csv
        from django.http import HttpResponse
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="salaries.csv"'
        writer = csv.writer(response)
        
        # Added Total Earnings and Deductions to the CSV export for better reporting
        writer.writerow(['Employee', 'Month', 'Year', 'Total Earnings', 'Total Deductions', 'Net Salary'])
        for obj in queryset:
            writer.writerow([
                obj.employee, 
                obj.month, 
                obj.year, 
                obj.total_earnings,
                obj.total_deductions,
                obj.net_salary
            ])
        return response
    
    export_to_csv.short_description = "Export Selected to CSV"