import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.apps import apps
from django.core.exceptions import FieldError, ValidationError
from django.contrib.auth.decorators import login_required

@login_required
@require_GET
def get_master_list(request, model_type):
    """Dynamically fetches all records for the requested master table."""
    try:
        ModelClass = apps.get_model(app_label='masters', model_name=model_type)
        # .values() converts the queryset into a list of dictionaries, perfect for JSON
        records = list(ModelClass.objects.all().values())
        return JsonResponse({'success': True, 'records': records})
    except LookupError:
        return JsonResponse({'success': False, 'error': f'Master table {model_type} does not exist.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@login_required
@require_POST
def save_master_record(request):
    """Dynamically saves a record, handling both text data and file uploads."""
    try:
        # 1. Grab data from FormData (request.POST instead of json.loads)
        model_type = request.POST.get('model_type')
        record_id = request.POST.get('id')
        
        if not model_type:
            return JsonResponse({'success': False, 'error': 'Missing model_type.'}, status=400)

        ModelClass = apps.get_model(app_label='masters', model_name=model_type)
        
        # 2. Extract standard fields
        data = {key: value for key, value in request.POST.items() if key not in ['model_type', 'id']}
        
        # 3. Extract uploaded files
        files = {key: value for key, value in request.FILES.items()}
        
        if record_id:
            # Updating an existing record
            ModelClass.objects.filter(id=record_id).update(**data)
            record = ModelClass.objects.get(id=record_id)
            # Attach any new files
            for file_field, file_obj in files.items():
                setattr(record, file_field, file_obj)
            record.save()
            message = f'{model_type} updated successfully!'
        else:
            # Creating a new record with text data + files combined
            create_data = {**data, **files}
            ModelClass.objects.create(**create_data)
            message = f'{model_type} created successfully!'
        
        return JsonResponse({'success': True, 'message': message}, status=201)

    except (FieldError, ValidationError) as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Server error: {str(e)}'}, status=500)