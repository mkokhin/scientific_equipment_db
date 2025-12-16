from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.core.paginator import Paginator
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from .models import Publication
from .forms import PublicationForm, PublicationFilterForm


@login_required
def publication_list(request):
    publications = Publication.objects.prefetch_related('authors', 'experiments').all()
    
    form = PublicationFilterForm(request.GET)
    if form.is_valid():
        if form.cleaned_data.get('title'):
            publications = publications.filter(
                title__icontains=form.cleaned_data['title']
            )
        if form.cleaned_data.get('authors'):
            publications = publications.filter(
                authors__in=form.cleaned_data['authors']
            ).distinct()
        if form.cleaned_data.get('year_from'):
            publications = publications.filter(
                year__gte=form.cleaned_data['year_from']
            )
        if form.cleaned_data.get('year_to'):
            publications = publications.filter(
                year__lte=form.cleaned_data['year_to']
            )
        if form.cleaned_data.get('status'):
            publications = publications.filter(
                status__in=form.cleaned_data['status']
            )
        if form.cleaned_data.get('publication_type'):
            publications = publications.filter(
                publication_type__in=form.cleaned_data['publication_type']
            )
    
    # Pagination
    paginator = Paginator(publications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'publications/list.html', {
        'page_obj': page_obj,
        'form': form,
        'total_count': publications.count()
    })


@login_required
def publication_detail(request, pk):
    publication = get_object_or_404(
        Publication.objects.prefetch_related('authors', 'experiments'),
        pk=pk
    )
    
    return render(request, 'publications/detail.html', {
        'publication': publication
    })


@login_required
def publication_create(request):
    if request.method == 'POST':
        form = PublicationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            publication = form.save(commit=False)
            publication.created_by = request.user
            publication.save()
            
            # Save many-to-many relationships
            form.save_m2m()
            
            messages.success(request, 'Публикация успешно создана.')
            return redirect('publications:detail', pk=publication.pk)
    else:
        form = PublicationForm(user=request.user)
    
    return render(request, 'publications/form.html', {'form': form})


@login_required
def publication_update(request, pk):
    publication = get_object_or_404(Publication, pk=pk)
    
    # Check if user is an author or has permission
    if not (request.user in publication.authors.all() or 
            request.user.is_staff):
        messages.error(request, 'Вы не можете редактировать эту публикацию.')
        return redirect('publications:detail', pk=publication.pk)
    
    if request.method == 'POST':
        form = PublicationForm(
            request.POST, 
            request.FILES, 
            instance=publication,
            user=request.user
        )
        if form.is_valid():
            publication = form.save()
            form.save_m2m()
            
            messages.success(request, 'Публикация успешно обновлена.')
            return redirect('publications:detail', pk=publication.pk)
    else:
        # Convert keywords list to string
        initial = {}
        if publication.keywords:
            initial['keywords'] = publication.keywords
        
        form = PublicationForm(
            instance=publication,
            initial=initial,
            user=request.user
        )
    
    return render(request, 'publications/form.html', {
        'form': form,
        'publication': publication
    })


@login_required
def publication_delete(request, pk):
    publication = get_object_or_404(Publication, pk=pk)
    
    # Check if user is an author or has permission
    if not (request.user in publication.authors.all() or 
            request.user.is_staff):
        messages.error(request, 'Вы не можете удалить эту публикацию.')
        return redirect('publications:detail', pk=publication.pk)
    
    if request.method == 'POST':
        publication_title = publication.title
        publication.delete()
        messages.success(request, f'Публикация "{publication_title}" удалена.')
        return redirect('publications:list')
    
    return render(request, 'publications/confirm_delete.html', {
        'publication': publication
    })


@login_required
def export_publications_excel(request):
    publications = Publication.objects.prefetch_related('authors').all()
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Публикации"
    
    # Headers
    headers = [
        'ID', 'Название', 'Авторы', 'Тип', 'Журнал/Конференция',
        'Год', 'Том', 'Номер', 'Страницы', 'DOI', 'Статус',
        'Количество цитирований', 'Создана'
    ]
    
    for col_num, header in enumerate(headers, 1):
        col_letter = get_column_letter(col_num)
        ws[f'{col_letter}1'] = header
    
    # Data
    for row_num, publication in enumerate(publications, 2):
        ws[f'A{row_num}'] = publication.id
        ws[f'B{row_num}'] = publication.title
        ws[f'C{row_num}'] = publication.get_authors_string()
        ws[f'D{row_num}'] = publication.get_publication_type_display()
        ws[f'E{row_num}'] = publication.journal or publication.conference or ''
        ws[f'F{row_num}'] = publication.year
        ws[f'G{row_num}'] = publication.volume or ''
        ws[f'H{row_num}'] = publication.issue or ''
        ws[f'I{row_num}'] = publication.pages or ''
        ws[f'J{row_num}'] = publication.doi or ''
        ws[f'K{row_num}'] = publication.get_status_display()
        ws[f'L{row_num}'] = publication.citations_count
        ws[f'M{row_num}'] = publication.created_at.strftime('%d.%m.%Y %H:%M')
    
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
    response['Content-Disposition'] = 'attachment; filename=publications.xlsx'
    wb.save(response)
    
    return response