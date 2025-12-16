from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.core.paginator import Paginator

from .models import Equipment, EquipmentType, MaintenanceLog
from .forms import EquipmentForm, EquipmentFilterForm, MaintenanceLogForm
from users.decorators import role_required


@login_required
def equipment_list(request):
    equipment_list = Equipment.objects.select_related(
        'equipment_type', 'responsible'
    ).all()
    
    form = EquipmentFilterForm(request.GET)
    if form.is_valid():
        if form.cleaned_data.get('name'):
            equipment_list = equipment_list.filter(
                name__icontains=form.cleaned_data['name']
            )
        if form.cleaned_data.get('equipment_type'):
            equipment_list = equipment_list.filter(
                equipment_type=form.cleaned_data['equipment_type']
            )
        if form.cleaned_data.get('status'):
            equipment_list = equipment_list.filter(
                status=form.cleaned_data['status']
            )
        if form.cleaned_data.get('location'):
            equipment_list = equipment_list.filter(
                location__icontains=form.cleaned_data['location']
            )
    
    # Pagination
    paginator = Paginator(equipment_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'equipment/list.html', {
        'page_obj': page_obj,
        'form': form,
        'total_count': equipment_list.count()
    })


@login_required
def equipment_detail(request, pk):
    equipment = get_object_or_404(
        Equipment.objects.select_related('equipment_type', 'responsible'),
        pk=pk
    )
    maintenance_logs = equipment.maintenance_logs.all()
    
    return render(request, 'equipment/detail.html', {
        'equipment': equipment,
        'maintenance_logs': maintenance_logs
    })


@role_required(['operator', 'admin'])
def equipment_create(request):
    if request.method == 'POST':
        form = EquipmentForm(request.POST)
        if form.is_valid():
            equipment = form.save()
            messages.success(request, f'Оборудование "{equipment.name}" успешно создано.')
            return redirect('equipment:detail', pk=equipment.pk)
    else:
        form = EquipmentForm()
    
    return render(request, 'equipment/form.html', {'form': form})


@role_required(['operator', 'admin'])
def equipment_update(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    
    if request.method == 'POST':
        form = EquipmentForm(request.POST, instance=equipment)
        if form.is_valid():
            equipment = form.save()
            messages.success(request, f'Оборудование "{equipment.name}" успешно обновлено.')
            return redirect('equipment:detail', pk=equipment.pk)
    else:
        form = EquipmentForm(instance=equipment)
    
    return render(request, 'equipment/form.html', {'form': form, 'equipment': equipment})


@role_required(['admin'])
def equipment_delete(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    
    if request.method == 'POST':
        equipment_name = equipment.name
        equipment.delete()
        messages.success(request, f'Оборудование "{equipment_name}" успешно удалено.')
        return redirect('equipment:list')
    
    return render(request, 'equipment/confirm_delete.html', {'equipment': equipment})


@login_required
def equipment_search(request):
    query = request.GET.get('q', '')
    
    if query:
        equipment = Equipment.objects.filter(
            Q(name__icontains=query) |
            Q(inventory_number__icontains=query) |
            Q(serial_number__icontains=query)
        ).select_related('equipment_type')[:10]
        
        results = [
            {
                'id': eq.id,
                'name': eq.name,
                'inventory_number': eq.inventory_number,
                'type': eq.equipment_type.name,
                'location': eq.location,
                'status': eq.get_status_display(),
                'available': eq.is_available()
            }
            for eq in equipment
        ]
    else:
        results = []
    
    return JsonResponse({'results': results})


@role_required(['operator', 'admin'])
def maintenance_log_create(request, equipment_pk):
    equipment = get_object_or_404(Equipment, pk=equipment_pk)
    
    if request.method == 'POST':
        form = MaintenanceLogForm(request.POST)
        if form.is_valid():
            maintenance_log = form.save(commit=False)
            maintenance_log.equipment = equipment
            maintenance_log.save()
            
            messages.success(request, 'Запись об обслуживании добавлена.')
            return redirect('equipment:detail', pk=equipment.pk)
    else:
        form = MaintenanceLogForm(initial={'performed_by': request.user})
    
    return render(request, 'equipment/maintenance_form.html', {
        'form': form,
        'equipment': equipment
    })