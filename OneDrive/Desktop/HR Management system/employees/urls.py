from django.urls import path
from . import views

urlpatterns = [
    # Employee Directory / List View
    path('list/', views.employee_list, name='employee_list'),
    
    # Onboarding / Add New Employee
    path('add/', views.add_employee, name='add_employee'),
    
    # Profile Update / Edit Employee
    path('edit/<int:emp_id>/', views.edit_employee, name='edit_employee'),
    
    # Quick Status Toggle (Active/Inactive)
    path('toggle-status/<int:emp_id>/', views.toggle_status, name='toggle_status'),
    
    
    # urls.py
    path('employees/<int:pk>/delete/', views.delete_employee, name='delete_employee'),
]