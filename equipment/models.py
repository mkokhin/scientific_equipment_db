from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class EquipmentType(models.Model):
    name = models.CharField(_('Название типа'), max_length=100, unique=True)
    description = models.TextField(_('Описание'), blank=True)

    class Meta:
        verbose_name = _('Тип оборудования')
        verbose_name_plural = _('Типы оборудования')

    def __str__(self):
        return self.name


class Equipment(models.Model):
    class Status(models.TextChoices):
        OPERATIONAL = 'operational', _('Рабочее')
        MAINTENANCE = 'maintenance', _('На обслуживании')
        BROKEN = 'broken', _('Сломанное')
        DECOMMISSIONED = 'decommissioned', _('Списано')

    name = models.CharField(_('Название'), max_length=200)
    equipment_type = models.ForeignKey(
        EquipmentType,
        on_delete=models.PROTECT,
        verbose_name=_('Тип оборудования')
    )
    inventory_number = models.CharField(
        _('Инвентарный номер'),
        max_length=50,
        unique=True
    )
    serial_number = models.CharField(
        _('Серийный номер'),
        max_length=100,
        blank=True
    )
    location = models.CharField(_('Местоположение'), max_length=200)
    responsible = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='responsible_equipment',
        verbose_name=_('Ответственный')
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPERATIONAL,
        verbose_name=_('Статус')
    )
    specifications = models.JSONField(
        _('Технические характеристики'),
        default=dict,
        blank=True
    )
    purchase_date = models.DateField(_('Дата приобретения'), null=True, blank=True)
    warranty_until = models.DateField(_('Гарантия до'), null=True, blank=True)
    description = models.TextField(_('Описание'), blank=True)
    created_at = models.DateTimeField(_('Создано'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлено'), auto_now=True)

    class Meta:
        verbose_name = _('Оборудование')
        verbose_name_plural = _('Оборудование')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.inventory_number})"

    def is_available(self):
        return self.status == self.Status.OPERATIONAL


class MaintenanceLog(models.Model):
    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        related_name='maintenance_logs'
    )
    date = models.DateField(_('Дата обслуживания'))
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        verbose_name=_('Выполнил')
    )
    description = models.TextField(_('Описание работ'))
    next_maintenance_date = models.DateField(
        _('Следующее обслуживание'),
        null=True,
        blank=True
    )
    cost = models.DecimalField(
        _('Стоимость работ'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = _('Запись обслуживания')
        verbose_name_plural = _('Журнал обслуживания')
        ordering = ['-date']

    def __str__(self):
        return f"Обслуживание {self.equipment.name} - {self.date}"