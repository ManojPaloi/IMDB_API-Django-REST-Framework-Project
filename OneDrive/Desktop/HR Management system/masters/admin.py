from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import *


admin.site.register(Designation)
admin.site.register(Department)
admin.site.register(Section)
admin.site.register(PayGrade)
admin.site.register(PaymentHead)
admin.site.register(TaxHead)
admin.site.register(ProfessionalTax)
admin.site.register(LoanHead)
admin.site.register(Allotment)
admin.site.register(PayBand)