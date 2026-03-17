from django.db import models

class Employee(models.Model):
    # --- HARDCODED DROPDOWN CHOICES ---
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other')
    )
    
    ACCOUNT_TYPE_CHOICES = (
        ('Savings', 'Savings'),
        ('Current', 'Current'),
        ('Salary', 'Salary')
    )

    # ==========================================
    # 1. REQUIRED DETAIL (Linked to Master Tables)
    # ==========================================
    employee_id = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name="EMPLOYEE ID-(CPF/GPF NUMBER)"
    )
    
    # ForeignKeys to Masters
    section = models.ForeignKey('masters.Section', on_delete=models.SET_NULL, null=True, blank=True)
    designation = models.ForeignKey('masters.Designation', on_delete=models.SET_NULL, null=True, blank=True)
    grade = models.ForeignKey('masters.PayGrade', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Grade")
    department = models.ForeignKey('masters.Department', on_delete=models.SET_NULL, null=True, blank=True)

    # ==========================================
    # 2. GENERAL DETAIL
    # ==========================================
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    surname_name = models.CharField(max_length=100, verbose_name="Surname Name")
    
    image = models.ImageField(upload_to='employees/profiles/', blank=True, null=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True, null=True)
    
    email = models.EmailField(unique=True, blank=True, null=True)
    mobile_no = models.CharField(max_length=15, blank=True, null=True) # Will show +91 in UI
    
    pan_card_number = models.CharField(max_length=20, blank=True, null=True)
    aadhar_card_number = models.CharField(max_length=20, blank=True, null=True)
    
    # Bank Details
    bank_account_number = models.CharField(max_length=50, blank=True, null=True)
    bank_name = models.CharField(max_length=150, blank=True, null=True)
    account_type = models.CharField(max_length=50, choices=ACCOUNT_TYPE_CHOICES, blank=True, null=True)
    branch_name = models.CharField(max_length=150, blank=True, null=True)
    ifsc_code = models.CharField(max_length=20, blank=True, null=True, verbose_name="IFSC Code")

    # ==========================================
    # 3. PAYMENT DETAIL
    # ==========================================
    basic_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    level = models.ForeignKey('masters.PayBand', on_delete=models.SET_NULL, null=True, blank=True)

    # ==========================================
    # 4. EMPLOYMENT STATUS (Crucial for Edit Logic)
    # ==========================================
    # This enables the Green/Red status buttons you requested
    is_active = models.BooleanField(default=True, verbose_name="Employment Status")

    # ==========================================
    # SYSTEM TRACKING
    # ==========================================
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        full_name = f"{self.first_name} {self.middle_name if self.middle_name else ''} {self.surname_name}".replace("  ", " ")
        return f"{full_name} ({self.employee_id})"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Employee"
        verbose_name_plural = "Employees"