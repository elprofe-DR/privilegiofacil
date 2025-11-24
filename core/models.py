from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from decimal import Decimal


# 1. User Model
class User(AbstractUser):
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    is_manager = models.BooleanField(default=True)

    def __str__(self):
        return self.username


# 2. Condominium Model
class Condominium(models.Model):
    manager = models.ForeignKey(User, on_delete=models.CASCADE, related_name='condominiums')
    name = models.CharField(max_length=255)
    address = models.TextField()
    rnc = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("RNC (Tax ID)"))
    # New Field: Interest Rate (e.g., 3.00 for 3%)
    interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=3.00,
        help_text="Monthly penalty interest rate (%)",
        verbose_name=_("Monthly Interest Rate %")
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# 3. Delinquent Owner Model
class DelinquentOwner(models.Model):
    condominium = models.ForeignKey(Condominium, on_delete=models.CASCADE, related_name='delinquents')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    apartment_number = models.CharField(max_length=50)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    cedula = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Cédula/ID"))

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.apartment_number}"


# 4. Case Model
class Case(models.Model):
    STATUS_CHOICES = [
        ('open', _('Open')),
        ('assembly_pending', _('Assembly Pending')),
        ('assembly_held', _('Assembly Held')),
        ('notification_sent', _('Notification Sent')),
        ('filed', _('Filed at Registry')),
        ('closed', _('Closed')),
        ('paid', _('Paid')),
    ]

    owner = models.ForeignKey(DelinquentOwner, on_delete=models.CASCADE, related_name='cases')
    condominium = models.ForeignKey(Condominium, on_delete=models.CASCADE, related_name='cases')
    debt_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Principal Debt Amount"))
    maintenance_fee = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Monthly Fee"))
    months_owed = models.IntegerField(default=1)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Boolean flags for key document milestones
    is_convocatoria_generated = models.BooleanField(default=False)
    is_acta_generated = models.BooleanField(default=False)
    is_acto_alguacil_generated = models.BooleanField(default=False)
    is_certificacion_generated = models.BooleanField(default=False)

    def __str__(self):
        return f"Case #{self.id} - {self.owner}"

    @property
    def total_with_interest(self):
        """
        Calculates the total debt including simple interest.
        Formula: Principal + (Principal * (Rate/100) * Months)
        """
        principal = self.debt_amount
        rate = self.condominium.interest_rate
        time = self.months_owed

        interest = principal * (rate / Decimal(100)) * Decimal(time)
        return principal + interest