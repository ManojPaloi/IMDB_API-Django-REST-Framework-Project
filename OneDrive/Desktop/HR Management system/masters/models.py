from django.db import models


# -----------------------------
# ENUMS
# -----------------------------

class PaymentType(models.TextChoices):
    ADDITION = "ADDITION", "Addition"
    DEDUCTION = "DEDUCTION", "Deduction"


class AmountType(models.TextChoices):
    PERCENT = "PERCENT", "Percent"
    FIXED = "FIXED", "Fixed"


# -----------------------------
# DESIGNATION
# -----------------------------

class Designation(models.Model):

    name = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# -----------------------------
# DEPARTMENT
# -----------------------------

class Department(models.Model):

    name = models.CharField(max_length=150)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# -----------------------------
# SECTION
# -----------------------------


class Section(models.Model):

    name = models.CharField(max_length=150)

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# -----------------------------
# PAY GRADE
# -----------------------------

class PayGrade(models.Model):

    name = models.CharField(max_length=100)

    start_from = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    upto = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.name


# -----------------------------
# PAYMENT HEAD
# -----------------------------

class PaymentHead(models.Model):
    name = models.CharField(max_length=150, verbose_name="Payment Head")
    
    # NEW FIELDS ADDED FROM DESIGN
    short_name = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., HRA, DA, GPF")
    attachment = models.FileField(upload_to='attachments/payment_heads/', blank=True, null=True)
    
    payment_type = models.CharField(
        max_length=20,
        choices=PaymentType.choices
    )
    
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    
    amount_type = models.CharField(
        max_length=20,
        choices=AmountType.choices
    )

    def __str__(self):
        return f"{self.name} ({self.short_name})" if self.short_name else self.name

# -----------------------------
# TAX HEAD
# -----------------------------

class TaxHead(models.Model):

    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    amount_type = models.CharField(
        max_length=20,
        choices=AmountType.choices
    )

    starting_from = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    upto = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.starting_from} - {self.upto}"


# -----------------------------
# PROFESSIONAL TAX
# -----------------------------

class ProfessionalTax(models.Model):

    salary_from = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    salary_upto = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.salary_from} - {self.salary_upto}"


# -----------------------------
# LOAN HEAD
# -----------------------------

class LoanHead(models.Model):

    name = models.CharField(max_length=150)

    def __str__(self):
        return self.name


# -----------------------------
# ALLOTMENT
# -----------------------------

class Allotment(models.Model):
    order_no = models.CharField(max_length=150, verbose_name="Order No.")
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    allotment_date = models.DateField()
    file = models.FileField(upload_to='attachments/allotments/', blank=True, null=True)

    def __str__(self):
        return self.order_no
    
    
    
# -----------------------------
# PAY BAND
# -----------------------------

class PayBand(models.Model):
    pay_band = models.CharField(max_length=150, verbose_name="Pay Band")
    from_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="From Amount")
    to_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="To Amount")

    def __str__(self):
        return f"{self.pay_band} ({self.from_amount} - {self.to_amount})"