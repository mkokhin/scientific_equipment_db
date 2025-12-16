from django import forms
from .models import Equipment, EquipmentType, MaintenanceLog


class EquipmentTypeForm(forms.ModelForm):
    class Meta:
        model = EquipmentType
        fields = ['name', 'description']


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = [
            'name', 'equipment_type', 'inventory_number', 'serial_number',
            'location', 'responsible', 'status', 'specifications',
            'purchase_date', 'warranty_until', 'description'
        ]
        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
            'warranty_until': forms.DateInput(attrs={'type': 'date'}),
            'specifications': forms.Textarea(attrs={'rows': 3}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class EquipmentFilterForm(forms.Form):
    name = forms.CharField(required=False, label='Название')
    equipment_type = forms.ModelChoiceField(
        queryset=EquipmentType.objects.all(),
        required=False,
        label='Тип оборудования'
    )
    status = forms.ChoiceField(
        choices=[('', 'Все')] + Equipment.Status.choices,
        required=False,
        label='Статус'
    )
    location = forms.CharField(required=False, label='Местоположение')


class MaintenanceLogForm(forms.ModelForm):
    class Meta:
        model = MaintenanceLog
        fields = ['date', 'description', 'performed_by', 
                 'next_maintenance_date', 'cost']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }