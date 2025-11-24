from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Condominium, DelinquentOwner, Case
from .forms import CondominiumForm, DelinquentOwnerForm, CaseForm

from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.db.models import Q

# 1. Dashboard View
from django.db.models import \
    Q  # Add this import at the very top of the file if not present, or I will include full file below to be safe.


# ... (Previous imports remain, but let's just replace the dashboard function)

# 1. Dashboard View (Updated with Search)
@login_required
def dashboard(request):
    query = request.GET.get('q')  # Get the search term from the URL

    condos = Condominium.objects.filter(manager=request.user)
    cases = Case.objects.filter(condominium__manager=request.user).order_by('-created_at')

    if query:
        # Filter cases by Owner Name (First or Last) or Apartment Number
        cases = cases.filter(
            Q(owner__first_name__icontains=query) |
            Q(owner__last_name__icontains=query) |
            Q(owner__apartment_number__icontains=query)
        )

    return render(request, 'dashboard.html', {'condos': condos, 'cases': cases, 'query': query})

# 2. Registration View
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

# 3. Add Condominium View
@login_required
def add_condominium(request):
    if request.method == 'POST':
        form = CondominiumForm(request.POST)
        if form.is_valid():
            condo = form.save(commit=False)
            condo.manager = request.user
            condo.save()
            return redirect('dashboard')
    else:
        form = CondominiumForm()
    return render(request, 'add_condominium.html', {'form': form})

# 4. Add Delinquent Owner View
@login_required
def add_owner(request, condo_id):
    condo = get_object_or_404(Condominium, id=condo_id, manager=request.user)
    if request.method == 'POST':
        form = DelinquentOwnerForm(request.POST)
        if form.is_valid():
            owner = form.save(commit=False)
            owner.condominium = condo
            owner.save()
            return redirect('dashboard') # Ideally redirect to condo detail
    else:
        form = DelinquentOwnerForm()
    return render(request, 'add_owner.html', {'form': form, 'condo': condo})

# 5. Create Case View
@login_required
def create_case(request):
    if request.method == 'POST':
        form = CaseForm(request.user, request.POST)
        if form.is_valid():
            case = form.save(commit=False)
            case.condominium = case.owner.condominium
            case.save()
            return redirect('dashboard')
    else:
        form = CaseForm(request.user)
    return render(request, 'create_case.html', {'form': form})


# 6. Generate Convocatoria PDF View
@login_required
def generate_convocatoria_pdf(request, case_id):
    case = get_object_or_404(Case, id=case_id, condominium__manager=request.user)
    template_path = 'convocatoria_pdf.html'
    context = {'case': case, 'user': request.user}

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="convocatoria_case_{case.id}.pdf"'

    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(
        html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')

    # Mark the document as generated in the database
    case.is_convocatoria_generated = True
    case.save()

    return response


# 7. Generate Acta PDF View
@login_required
def generate_acta_pdf(request, case_id):
    case = get_object_or_404(Case, id=case_id, condominium__manager=request.user)
    template_path = 'acta_pdf.html'
    context = {'case': case, 'user': request.user}

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="acta_case_{case.id}.pdf"'

    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(
        html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')

    # Mark the document as generated
    case.is_acta_generated = True
    case.save()

    return response


# 8. Generate Certificación PDF View
@login_required
def generate_certificacion_pdf(request, case_id):
    case = get_object_or_404(Case, id=case_id, condominium__manager=request.user)
    template_path = 'certificacion_pdf.html'
    context = {'case': case, 'user': request.user}

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="certificacion_case_{case.id}.pdf"'

    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(
        html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')

    # Mark the document as generated
    case.is_certificacion_generated = True
    case.save()

    return response


# 9. Case Detail and Update View
@login_required
def case_detail(request, case_id):
    case = get_object_or_404(Case, id=case_id, condominium__manager=request.user)

    if request.method == 'POST':
        # Manually update specific fields to keep it simple
        new_status = request.POST.get('status')
        new_months = request.POST.get('months_owed')

        if new_status:
            case.status = new_status
        if new_months:
            case.months_owed = int(new_months)

        case.save()
        return redirect('case_detail', case_id=case.id)

    return render(request, 'case_detail.html', {'case': case})


# 10. Generate Acto de Alguacil PDF View
@login_required
def generate_acto_alguacil_pdf(request, case_id):
    case = get_object_or_404(Case, id=case_id, condominium__manager=request.user)
    template_path = 'acto_alguacil_pdf.html'
    context = {'case': case, 'user': request.user}

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="acto_alguacil_case_{case.id}.pdf"'

    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(
        html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')

    # Mark the document as generated
    case.is_acto_alguacil_generated = True
    case.save()

    return response