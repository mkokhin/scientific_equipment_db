import json
from django import forms
from django.core.exceptions import ValidationError
from .models import Experiment, ExperimentComment


class ExperimentForm(forms.ModelForm):
    class Meta:
        model = Experiment
        fields = [
            'equipment', 'title', 'description', 'objective', 'hypothesis',
            'scheduled_date', 'samples', 'equipment_settings',
            'environmental_conditions', 'priority', 'protocol_file',
            'raw_data_file'
        ]
        widgets = {
            'scheduled_date': forms.DateInput(attrs={'type': 'date'}),
            'equipment_settings': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Введите настройки в формате JSON'
            }),
            'environmental_conditions': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Введите условия в формате JSON'
            }),
            'samples': forms.Textarea(attrs={'rows': 3}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'objective': forms.Textarea(attrs={'rows': 3}),
            'hypothesis': forms.Textarea(attrs={'rows': 2}),
        }

    def clean_equipment_settings(self):
        settings = self.cleaned_data.get('equipment_settings')
        if settings:
            try:
                if isinstance(settings, str):
                    json.loads(settings)
            except json.JSONDecodeError:
                raise ValidationError('Некорректный формат JSON')
        return settings

    def clean_environmental_conditions(self):
        conditions = self.cleaned_data.get('environmental_conditions')
        if conditions:
            try:
                if isinstance(conditions, str):
                    json.loads(conditions)
            except json.JSONDecodeError:
                raise ValidationError('Некорректный формат JSON')
        return conditions


class ExperimentStatusForm(forms.ModelForm):
    class Meta:
        model = Experiment
        fields = ['status', 'results_summary', 'conclusions']
        widgets = {
            'results_summary': forms.Textarea(attrs={'rows': 4}),
            'conclusions': forms.Textarea(attrs={'rows': 3}),
        }


class ExperimentFilterForm(forms.Form):
    STATUS_CHOICES = [('', 'Все')] + Experiment.Status.choices
    
    title = forms.CharField(required=False, label='Название')
    equipment = forms.ModelChoiceField(
        queryset=Experiment.objects.none(),
        required=False,
        label='Оборудование'
    )
    user = forms.ModelChoiceField(
        queryset=Experiment.objects.none(),
        required=False,
        label='Исследователь'
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        label='Статус'
    )
    start_date = forms.DateField(
        required=False,
        label='С даты',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    end_date = forms.DateField(
        required=False,
        label='По дату',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['equipment'].queryset = Experiment.objects.values_list(
            'equipment', flat=True
        ).distinct()
        self.fields['user'].queryset = Experiment.objects.values_list(
            'user', flat=True
        ).distinct()


class ExperimentCommentForm(forms.ModelForm):
    class Meta:
        model = ExperimentComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Введите комментарий...'})
        }