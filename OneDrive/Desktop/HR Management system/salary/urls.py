from django.urls import path
from . import views

urlpatterns = [
    # 1. The main list: "Make Employee Salary"
    path('make-list/', views.make_salary_list, name='make_salary_list'),

    # 2. The detail processing form: "Add/Edit Salary"
    # This takes the employee ID as a parameter to fetch their specific data
    path('process/<int:emp_id>/', views.add_edit_salary, name='add_edit_salary'),
]