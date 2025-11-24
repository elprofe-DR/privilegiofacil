from django import forms
from .models import Condominium, DelinquentOwner, Case


# 1. Condominium Form
class CondominiumForm(forms.ModelForm):
    class Meta:
        model = Condominium
        fields = ['name', 'address', 'rnc', 'interest_rate']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Torre Anacaona'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Full Address'}),
            'rnc': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tax ID'}),
            'interest_rate': forms.NumberInput(attrs={'class': 'form-control'}),
        }


# 2. Owner Form
class DelinquentOwnerForm(forms.ModelForm):
    class Meta:
        model = DelinquentOwner
        fields = ['first_name', 'last_name', 'apartment_number', 'email', 'phone', 'cedula']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'apartment_number': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'cedula': forms.TextInput(attrs={'class': 'form-control'}),
        }


# 3. Case Form
class CaseForm(forms.ModelForm):
    class Meta:
        model = Case
        fields = ['owner', 'debt_amount', 'maintenance_fee', 'months_owed']
        widgets = {
            'owner': forms.Select(attrs={'class': 'form-select'}),
            'debt_amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'maintenance_fee': forms.NumberInput(attrs={'class': 'form-control'}),
            'months_owed': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, user, *args, **kwargs):
        super(CaseForm, self).__init__(*args, **kwargs)
        # Only show owners that belong to condominiums managed by this user
        self.fields['owner'].queryset = DelinquentOwner.objects.filter(condominium__manager=user)