from django.shortcuts import render, redirect, get_object_or_404
from .models import Employee
from masters.models import Section, Designation, PayGrade, Department, PayBand
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q

def employee_list(request):
    query = request.GET.get('search', '')
    dept_filter = request.GET.get('dept', '')
    
    # All employees for the Autocomplete JSON
    employees_all = Employee.objects.all().select_related('designation', 'department')
    
    # Filtered employees for the Table
    employees = employees_all
    if query:
        employees = employees.filter(
            Q(first_name__icontains=query) | 
            Q(surname_name__icontains=query) | 
            Q(employee_id__icontains=query)
        )
    
    if dept_filter:
        employees = employees.filter(department_id=dept_filter)

    context = {
        'employees': employees,
        'employees_all': employees_all, # Add this line
        'total_count': Employee.objects.count(),
        'active_count': Employee.objects.filter(is_active=True).count(),
        'departments': Department.objects.all(),
    }
    return render(request, 'employees/employee_list.html', context)






def add_employee(request):
    """
    Handles New Employee Enrollment
    """
    if request.method == "POST":
        try:
            Employee.objects.create(
                # System Info
                employee_id=request.POST.get('employee_id'),
                is_active=(request.POST.get('status') == 'active'),
                
                # Organization
                section_id=request.POST.get('section') or None,
                designation_id=request.POST.get('designation') or None,
                grade_id=request.POST.get('grade') or None,
                department_id=request.POST.get('department') or None,
                
                # Personal
                first_name=request.POST.get('first_name'),
                middle_name=request.POST.get('middle_name'),
                surname_name=request.POST.get('surname_name'),
                gender=request.POST.get('gender'),
                email=request.POST.get('email'),
                mobile_no=request.POST.get('mobile_no'),
                image=request.FILES.get('image'),
                
                # Financial & Banking
                basic_pay=request.POST.get('basic_pay') or 0,
                level_id=request.POST.get('level') or None,
                bank_name=request.POST.get('bank_name'),
                bank_account_number=request.POST.get('bank_account_number'),
                ifsc_code=request.POST.get('ifsc_code'),
            )
            messages.success(request, f"Employee {request.POST.get('first_name')} enrolled successfully!")
            return redirect('employee_list')
        except Exception as e:
            messages.error(request, f"Error during enrollment: {str(e)}")

    context = {
        'sections': Section.objects.all(),
        'designations': Designation.objects.all(),
        'grades': PayGrade.objects.all(),
        'departments': Department.objects.all(),
        'paybands': PayBand.objects.all(),
        'is_edit': False
    }
    return render(request, 'employees/add_employee.html', context)





def edit_employee(request, emp_id):
    """
    Professional Profile Edit Logic
    """
    employee = get_object_or_404(Employee, id=emp_id)
    
    if request.method == "POST":
        # Update Fields
        employee.employee_id = request.POST.get('employee_id')
        employee.is_active = (request.POST.get('status') == 'active')
        
        employee.first_name = request.POST.get('first_name')
        employee.middle_name = request.POST.get('middle_name')
        employee.surname_name = request.POST.get('surname_name')
        
        employee.email = request.POST.get('email')
        employee.mobile_no = request.POST.get('mobile_no')
        employee.gender = request.POST.get('gender')
        
        employee.department_id = request.POST.get('department') or None
        employee.designation_id = request.POST.get('designation') or None
        employee.section_id = request.POST.get('section') or None
        employee.grade_id = request.POST.get('grade') or None
        
        employee.basic_pay = request.POST.get('basic_pay') or 0
        employee.level_id = request.POST.get('level') or None
        
        employee.bank_name = request.POST.get('bank_name')
        employee.bank_account_number = request.POST.get('bank_account_number')
        employee.ifsc_code = request.POST.get('ifsc_code')

        if request.FILES.get('image'):
            employee.image = request.FILES.get('image')
            
        employee.save()
        messages.success(request, f"Profile for {employee.first_name} updated successfully!")
        return redirect('employee_list')

    context = {
        'employee': employee,
        'sections': Section.objects.all(),
        'designations': Designation.objects.all(),
        'grades': PayGrade.objects.all(),
        'departments': Department.objects.all(),
        'paybands': PayBand.objects.all(),
        'is_edit': True
    }
    return render(request, 'employees/add_employee.html', context)





# Update your delete view to this:
def delete_employee(request, pk):
    if request.method == 'POST':
        employee = get_object_or_404(Employee, pk=pk)
        employee.delete()
        
        # Check if request is AJAX (for your smooth JavaScript deletion)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'ok', 'message': 'Deleted successfully'})
            
        messages.success(request, "Employee deleted successfully.")
        return redirect('employee_list')
    return redirect('employee_list')





def toggle_status(request, emp_id):
    """
    Quick Action to toggle Active/Inactive from list view
    """
    if request.method == "POST":
        emp = get_object_or_404(Employee, id=emp_id)
        status = request.POST.get('status') == 'active'
        emp.is_active = status
        emp.save()
        messages.info(request, f"Status updated for {emp.first_name}.")
    return redirect('employee_list')