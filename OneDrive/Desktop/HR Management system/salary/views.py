from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.core.serializers.json import DjangoJSONEncoder
from employees.models import Employee
from .models import Salary
from django.db.models import Q
from masters.models import Department, PaymentHead, ProfessionalTax, LoanHead
import json
import datetime
from decimal import Decimal, InvalidOperation # Import Decimal for safe money math

def make_salary_list(request):
    """
    Workforce Directory for Salary Processing.
    """
    now = datetime.datetime.now()
    current_month = request.GET.get('month', now.strftime('%B'))
    try:
        current_year = int(request.GET.get('year', now.year))
    except (ValueError, TypeError):
        current_year = now.year

    query = request.GET.get('search', '').strip()
    dept_filter = request.GET.get('dept', '').strip()

    employees = Employee.objects.filter(is_active=True).select_related('department', 'designation', 'section')

    if query:
        employees = employees.filter(
            Q(first_name__icontains=query) |
            Q(surname_name__icontains=query) |
            Q(employee_id__icontains=query) |
            Q(email__icontains=query) |
            Q(mobile_no__icontains=query)
        )

    if dept_filter:
        employees = employees.filter(department_id=dept_filter)

    processed_ids = set(
        Salary.objects.filter(month=current_month, year=current_year).values_list('employee_id', flat=True)
    )

    employees_list = list(employees)
    for emp in employees_list:
        emp.salary_processed = emp.id in processed_ids

    context = {
        'employees': employees_list,
        'current_month': current_month,
        'current_year': current_year,
        'months_list': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
        'departments': Department.objects.all(),
        'total_count': len(employees_list),
        'processed_count': len(processed_ids),
    }
    return render(request, 'salary/make_salary_list.html', context)


# Helper function to safely convert POST strings to Decimal
def safe_decimal(val):
    if not val:
        return Decimal('0.00')
    try:
        return Decimal(str(val))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal('0.00')

def add_edit_salary(request, emp_id):
    """
    Dynamic Salary Processing View
    Handles dynamic Payment Heads, Loan Heads, calculates percentages, 
    and saves them to the explicit database fields.
    """
    employee = get_object_or_404(Employee, id=emp_id)

    now = datetime.datetime.now()
    month = request.POST.get('month', request.GET.get('month', now.strftime('%B')))
    year = request.POST.get('year', request.GET.get('year', now.year))

    # Master Heads
    addition_heads = PaymentHead.objects.filter(payment_type="ADDITION")
    deduction_heads = PaymentHead.objects.filter(payment_type="DEDUCTION")
    loan_heads = LoanHead.objects.all()

    # Existing Salary Record
    salary_instance = Salary.objects.filter(
        employee=employee,
        month=month,
        year=year
    ).first()

    if request.method == "POST":
        try:
            if not salary_instance:
                salary_instance = Salary(
                    employee=employee,
                    month=month,
                    year=year
                )

            # -------------------------
            # Core Salary Fields
            # -------------------------
            salary_instance.basic_pay = safe_decimal(request.POST.get('basic_pay'))
            salary_instance.professional_tax = safe_decimal(request.POST.get('professional_tax'))

            # We'll still keep a fallback dictionary just in case a Master Table name 
            # doesn't match any column in your models.py
            dynamic_breakdown = {}

            # Combine addition and deduction heads for processing since the math logic is identical
            all_heads = list(addition_heads) + list(deduction_heads)

            # -------------------------
            # Process Additions & Deductions (Percentage Calculation)
            # -------------------------
            for head in all_heads:
                # 1. Get the raw amount the Admin typed into the box
                entered_val_str = request.POST.get(f'head_{head.id}', '0')
                entered_amount = safe_decimal(entered_val_str)
                
                # 2. Get the Percentage/Amount from the Master Table
                head_master_amount = safe_decimal(head.amount)
                
                # 3. Calculate Final Value
                type_str = str(head.amount_type).upper()
                if "PERCENT" in type_str or "%" in type_str or type_str == "P":
                    # It's a percentage: (Admin Amount * Master %) / 100
                    final_value = (entered_amount * head_master_amount) / Decimal('100')
                else:
                    # It's a flat amount: Just use what the admin typed
                    final_value = entered_amount

                # 4. Map to Model Field (e.g., Master "HRA" -> Model "hra")
                field_name = str(head.short_name).lower().strip()

                if hasattr(salary_instance, field_name):
                    setattr(salary_instance, field_name, final_value)
                else:
                    # Fallback if field doesn't exist in models.py
                    dynamic_breakdown[field_name] = float(final_value)

            # -------------------------
            # Process Loans
            # -------------------------
            for loan in loan_heads:
                loan_val_str = request.POST.get(f'loan_{loan.id}', '0')
                loan_amount = safe_decimal(loan_val_str)
                
                # Try short_name first, then name
                field_name = getattr(loan, 'short_name', getattr(loan, 'name', f'loan_{loan.id}'))
                field_name = str(field_name).lower().strip()

                if hasattr(salary_instance, field_name):
                    setattr(salary_instance, field_name, loan_amount)
                else:
                    dynamic_breakdown[field_name] = float(loan_amount)

            # Save fallback fields (Optional: requires a JSONField on your model)
            if hasattr(salary_instance, 'payment_breakdown'):
                salary_instance.payment_breakdown = dynamic_breakdown

            # -------------------------
            # Totals (From JS)
            # -------------------------
            salary_instance.total_earnings = safe_decimal(request.POST.get('total_earnings'))
            salary_instance.total_deductions = safe_decimal(request.POST.get('total_deductions'))
            salary_instance.loan_savings = safe_decimal(request.POST.get('loan_savings'))
            # net_salary will be auto-calculated in models.py save() method based on the totals above

            # -------------------------
            # Save
            # -------------------------
            salary_instance.save()

            messages.success(
                request,
                f"SUCCESS: Payroll for {employee.first_name} ({month} {year}) has been processed successfully."
            )

            return redirect('make_salary_list')

        except Exception as e:
            messages.error(
                request,
                f"ERROR: Could not process salary. {str(e)}"
            )

    context = {
        'employee': employee,
        'salary': salary_instance,
        'month': month,
        'year': year,
        'addition_heads': addition_heads,
        'deduction_heads': deduction_heads,
        'loan_heads': loan_heads,

        # JSON for JS calculations
        'payment_heads_json': json.dumps(
            list(
                PaymentHead.objects.values(
                    'id',
                    'short_name',
                    'amount',
                    'amount_type',
                    'payment_type'
                )
            ),
            cls=DjangoJSONEncoder
        ),

        'ptax_json': json.dumps(
            list(
                ProfessionalTax.objects.values(
                    'salary_from',
                    'salary_upto',
                    'tax_amount'
                )
            ),
            cls=DjangoJSONEncoder
        ),
    }

    return render(request, 'salary/add_salary.html', context)