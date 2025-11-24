from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Condominium, DelinquentOwner, Case

# Register the custom User model
admin.site.register(User, UserAdmin)

@admin.register(Condominium)
class CondominiumAdmin(admin.ModelAdmin):
    list_display = ('name', 'manager', 'rnc', 'created_at')
    search_fields = ('name', 'manager__username')

@admin.register(DelinquentOwner)
class DelinquentOwnerAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'apartment_number', 'condominium')
    list_filter = ('condominium',)
    search_fields = ('first_name', 'last_name', 'apartment_number', 'cedula')

@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'owner', 'condominium', 'debt_amount', 'status', 'created_at')
    list_filter = ('status', 'condominium')
    search_fields = ('owner__first_name', 'owner__last_name')