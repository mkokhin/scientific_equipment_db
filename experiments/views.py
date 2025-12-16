import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from .models import Experiment, ExperimentComment
from .forms import ExperimentForm, ExperimentStatusForm, ExperimentFilterForm, ExperimentCommentForm
from users.decorators import role_required


@login_required
def dashboard(request):
    user_experiments = Experiment.objects.filter(user=request.user)
    
    # Statistics
    stats = {
        'total': user_experiments.count(),
        'draft': user_experiments.filter(status='draft').count(),
        'in_progress': user_experiments.filter(status='in_progress').count(),
        'completed': user_experiments.filter(status='completed').count(),
        'cancelled': user_experiments.filter(status='cancelled').count(),
    }
    
    # Recent experiments
    recent_experiments = user_experiments.order_by('-created_at')[:5]
    
    # Upcoming experiments
    upcoming_experiments = user_experiments.filter(
        scheduled_date__gte=timezone.now().date(),
        status__in=['draft', 'in_progress']
    ).order_by('scheduled_date')[:5]
    
    return render(request, 'experiments/dashboard.html', {
        'stats': stats,
        'recent_experiments': recent_experiments,
        'upcoming_experiments': upcoming_experiments,
    })


@login_required
def experiment_list(request):
    if request.user.has_perm('experiments.can_view_all'):
        experiments = Experiment.objects.all()
    else:
        experiments = Experiment.objects.filter(user=request.user)
    
    experiments = experiments.select_related('equipment', 'user')
    
    form = ExperimentFilterForm(request.GET)
    if form.is_valid():
        if form.cleaned_data.get('title'):
            experiments = experiments.filter(
                title__icontains=form.cleaned_data['title']
            )
        if form.cleaned_data.get('equipment'):
            experiments = experiments.filter(
                equipment=form.cleaned_data['equipment']
            )
        if form.cleaned_data.get('user'):
            experiments = experiments.filter(
                user=form.cleaned_data['user']
            )
        if form.cleaned_data.get('status'):
            experiments = experiments.filter(
                status=form.cleaned_data['status']
            )
        if form.cleaned_data.get('start_date'):
            experiments = experiments.filter(
                scheduled_date__gte=form.cleaned_data['start_date']
            )
        if form.cleaned_data.get('end_date'):
            experiments = experiments.filter(
                scheduled_date__lte=form.cleaned_data['end_date']
            )
    
    # Pagination
    paginator = Paginator(experiments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'experiments/list.html', {
        'page_obj': page_obj,
        'form': form,
        'total_count': experiments.count()
    })


@login_required
def experiment_detail(request, pk):
    experiment = get_object_or_404(
        Experiment.objects.select_related('equipment', 'user'),
        pk=pk
    )
    
    # Check permission
    if not (experiment.user == request.user or 
            request.user.has_perm('experiments.can_view_all')):
        messages.error(request, 'У вас нет доступа к этому эксперименту.')
        return redirect('experiments:list')
    
    comments = experiment.comments.select_related('user').all()
    comment_form = ExperimentCommentForm()
    
    return render(request, 'experiments/detail.html', {
        'experiment': experiment,
        'comments': comments,
        'comment_form': comment_form
    })


@login_required
def experiment_create(request):
    if request.method == 'POST':
        form = ExperimentForm(request.POST, request.FILES)
        if form.is_valid():
            experiment = form.save(commit=False)
            experiment.user = request.user
            
            # Parse JSON fields
            if isinstance(experiment.equipment_settings, str):
                experiment.equipment_settings = json.loads(experiment.equipment_settings)
            if isinstance(experiment.environmental_conditions, str):
                experiment.environmental_conditions = json.loads(experiment.environmental_conditions)
            
            experiment.save()
            messages.success(request, 'Эксперимент успешно создан.')
            return redirect('experiments:detail', pk=experiment.pk)
    else:
        form = ExperimentForm()
    
    return render(request, 'experiments/form.html', {'form': form})


@login_required
def experiment_update(request, pk):
    experiment = get_object_or_404(Experiment, pk=pk)
    
    # Check permission
    if not (experiment.user == request.user and experiment.is_editable()):
        messages.error(request, 'Вы не можете редактировать этот эксперимент.')
        return redirect('experiments:detail', pk=experiment.pk)
    
    if request.method == 'POST':
        form = ExperimentForm(request.POST, request.FILES, instance=experiment)
        if form.is_valid():
            experiment = form.save()
            
            # Parse JSON fields
            if isinstance(experiment.equipment_settings, str):
                experiment.equipment_settings = json.loads(experiment.equipment_settings)
            if isinstance(experiment.environmental_conditions, str):
                experiment.environmental_conditions = json.loads(experiment.environmental_conditions)
            
            experiment.save()
            messages.success(request, 'Эксперимент успешно обновлен.')
            return redirect('experiments:detail', pk=experiment.pk)
    else:
        # Convert JSON to string for form
        initial = {}
        if experiment.equipment_settings:
            initial['equipment_settings'] = json.dumps(
                experiment.equipment_settings, ensure_ascii=False, indent=2
            )
        if experiment.environmental_conditions:
            initial['environmental_conditions'] = json.dumps(
                experiment.environmental_conditions, ensure_ascii=False, indent=2
            )
        
        form = ExperimentForm(instance=experiment, initial=initial)
    
    return render(request, 'experiments/form.html', {'form': form, 'experiment': experiment})


@login_required
def experiment_update_status(request, pk):
    experiment = get_object_or_404(Experiment, pk=pk)
    
    # Check permission
    if not (experiment.user == request.user or 
            request.user.has_perm('experiments.can_view_all')):
        messages.error(request, 'У вас нет доступа к этому эксперименту.')
        return redirect('experiments:list')
    
    if request.method == 'POST':
        form = ExperimentStatusForm(request.POST, instance=experiment)
        if form.is_valid():
            experiment = form.save()
            
            # Set start/end dates based on status
            if experiment.status == Experiment.Status.IN_PROGRESS and not experiment.start_date:
                experiment.start_date = timezone.now()
            elif experiment.status == Experiment.Status.COMPLETED and not experiment.end_date:
                experiment.end_date = timezone.now()
            
            experiment.save()
            messages.success(request, 'Статус эксперимента обновлен.')
            return redirect('experiments:detail', pk=experiment.pk)
    else:
        form = ExperimentStatusForm(instance=experiment)
    
    return render(request, 'experiments/status_form.html', {
        'form': form,
        'experiment': experiment
    })


@login_required
def experiment_add_comment(request, pk):
    experiment = get_object_or_404(Experiment, pk=pk)
    
    if request.method == 'POST':
        form = ExperimentCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.experiment = experiment
            comment.user = request.user
            comment.save()
            
            messages.success(request, 'Комментарий добавлен.')
    
    return redirect('experiments:detail', pk=experiment.pk)


@permission_required('experiments.can_export_data')
def export_experiments_excel(request):
    # Get filtered data
    experiments = Experiment.objects.select_related('equipment', 'user').all()
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Эксперименты"
    
    # Headers
    headers = [
        'ID', 'Название', 'Оборудование', 'Исследователь',
        'Статус', 'Приоритет', 'Запланированная дата',
        'Фактическое начало', 'Фактическое окончание',
        'Цель', 'Образцы', 'Создано'
    ]
    
    for col_num, header in enumerate(headers, 1):
        col_letter = get_column_letter(col_num)
        ws[f'{col_letter}1'] = header
    
    # Data
    for row_num, experiment in enumerate(experiments, 2):
        ws[f'A{row_num}'] = experiment.id
        ws[f'B{row_num}'] = experiment.title
        ws[f'C{row_num}'] = str(experiment.equipment)
        ws[f'D{row_num}'] = str(experiment.user)
        ws[f'E{row_num}'] = experiment.get_status_display()
        ws[f'F{row_num}'] = experiment.get_priority_display()
        ws[f'G{row_num}'] = experiment.scheduled_date.strftime('%d.%m.%Y') if experiment.scheduled_date else ''
        ws[f'H{row_num}'] = experiment.start_date.strftime('%d.%m.%Y %H:%M') if experiment.start_date else ''
        ws[f'I{row_num}'] = experiment.end_date.strftime('%d.%m.%Y %H:%M') if experiment.end_date else ''
        ws[f'J{row_num}'] = experiment.objective[:100]  # Limit length
        ws[f'K{row_num}'] = experiment.samples[:100]  # Limit length
        ws[f'L{row_num}'] = experiment.created_at.strftime('%d.%m.%Y %H:%M')
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Create response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=experiments.xlsx'
    wb.save(response)
    
    return response