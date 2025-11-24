from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('add_condominium/', views.add_condominium, name='add_condominium'),
    path('condominium/<int:condo_id>/add_owner/', views.add_owner, name='add_owner'),
    path('create_case/', views.create_case, name='create_case'),
    path('case/<int:case_id>/', views.case_detail, name='case_detail'),
    path('case/<int:case_id>/generate_convocatoria/', views.generate_convocatoria_pdf, name='generate_convocatoria_pdf'),
    path('case/<int:case_id>/generate_acta/', views.generate_acta_pdf, name='generate_acta_pdf'),
    path('case/<int:case_id>/generate_certificacion/', views.generate_certificacion_pdf, name='generate_certificacion_pdf'),
    path('case/<int:case_id>/generate_acto_alguacil/', views.generate_acto_alguacil_pdf, name='generate_acto_alguacil_pdf'),
]