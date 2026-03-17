from django.urls import path
from . import views

urlpatterns = [

    path('api/save/', views.save_master_record, name='api_save_master'),
    # Endpoint to fetch all records for a specific table
    path('api/list/<str:model_type>/', views.get_master_list, name='api_list_master'),

]