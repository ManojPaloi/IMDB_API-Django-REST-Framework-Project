from django.db import models
from employees.models import Employee
from decimal import Decimal  # Essential for money calculations

class Salary(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    year = models.IntegerField()
    processed_date = models.DateTimeField(auto_now_add=True)
    basic_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # --- Earnings ---
    hra = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    da = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    medical = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    night_guard = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    special_pay = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    authority_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    others_all = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    dep_all = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    arrear_da = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)

    # --- Deductions ---
    income_tax = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    gpf = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    hr = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    gsli = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    cpf_loan_recovery = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    cpf = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    gis = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    cgis = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    gpf_arr = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    aisgis = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    others_deduct = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    gisi87 = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    giss87 = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)

    # --- Loans ---
    cpf_loan = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    hbl_const = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    hbl_add = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    hbl_rep = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    festival_adv = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    computer_loan = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    gp_loan = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)

    # --- Totals & Summary ---
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    loan_savings = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    professional_tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # --- Fallback Field ---
    payment_breakdown = models.JSONField(null=True, blank=True, help_text="Stores any dynamic heads not explicitly defined as columns")

    def save(self, *args, **kwargs):
        """
        Calculates Net Salary safely by converting inputs to Decimal.
        This prevents the 'str - str' operand error.
        """
        # Ensure values are Decimals, defaulting to 0 if empty or None
        earnings = Decimal(str(self.total_earnings or 0))
        deductions = Decimal(str(self.total_deductions or 0))
        loans = Decimal(str(self.loan_savings or 0))
        
        # Calculation: Take-Home Salary
        self.net_salary = earnings - deductions - loans
        
        super(Salary, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.employee.first_name} {self.employee.surname_name} - {self.month}/{self.year}"

    class Meta:
        verbose_name_plural = "Salaries"
        ordering = ['-year', '-month']