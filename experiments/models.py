from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Experiment(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Черновик')
        IN_PROGRESS = 'in_progress', _('В процессе')
        COMPLETED = 'completed', _('Завершен')
        CANCELLED = 'cancelled', _('Отменен')

    class Priority(models.TextChoices):
        LOW = 'low', _('Низкий')
        MEDIUM = 'medium', _('Средний')
        HIGH = 'high', _('Высокий')
        URGENT = 'urgent', _('Срочный')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='experiments',
        verbose_name=_('Исследователь')
    )
    equipment = models.ForeignKey(
        'equipment.Equipment',
        on_delete=models.PROTECT,
        related_name='experiments',
        verbose_name=_('Оборудование')
    )
    
    # Basic information
    title = models.CharField(_('Название эксперимента'), max_length=200)
    description = models.TextField(_('Описание'), blank=True)
    objective = models.TextField(_('Цель эксперимента'))
    hypothesis = models.TextField(_('Гипотеза'), blank=True)
    
    # Timing
    scheduled_date = models.DateField(_('Запланированная дата'))
    start_date = models.DateTimeField(_('Фактическое начало'), null=True, blank=True)
    end_date = models.DateTimeField(_('Фактическое окончание'), null=True, blank=True)
    
    # Experimental parameters
    samples = models.TextField(_('Образцы/материалы'))
    equipment_settings = models.JSONField(
        _('Параметры настройки оборудования'),
        default=dict
    )
    environmental_conditions = models.JSONField(
        _('Условия окружающей среды'),
        default=dict,
        blank=True
    )
    
    # Status and metadata
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        verbose_name=_('Статус')
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        verbose_name=_('Приоритет')
    )
    
    # Results
    results_summary = models.TextField(_('Краткие результаты'), blank=True)
    conclusions = models.TextField(_('Выводы'), blank=True)
    
    # Files
    protocol_file = models.FileField(
        _('Файл протокола'),
        upload_to='experiments/protocols/',
        null=True,
        blank=True
    )
    raw_data_file = models.FileField(
        _('Файл исходных данных'),
        upload_to='experiments/raw_data/',
        null=True,
        blank=True
    )
    
    # System fields
    created_at = models.DateTimeField(_('Создано'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлено'), auto_now=True)

    class Meta:
        verbose_name = _('Эксперимент')
        verbose_name_plural = _('Эксперименты')
        ordering = ['-scheduled_date', '-created_at']
        permissions = [
            ('can_view_all', 'Может просматривать все эксперименты'),
            ('can_export_data', 'Может экспортировать данные'),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def duration(self):
        if self.start_date and self.end_date:
            return self.end_date - self.start_date
        return None

    def is_editable(self):
        return self.status in [self.Status.DRAFT, self.Status.IN_PROGRESS]


class ExperimentComment(models.Model):
    experiment = models.ForeignKey(
        Experiment,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='experiment_comments'
    )
    content = models.TextField(_('Комментарий'))
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлен'), auto_now=True)

    class Meta:
        verbose_name = _('Комментарий к эксперименту')
        verbose_name_plural = _('Комментарии к экспериментам')
        ordering = ['-created_at']

    def __str__(self):
        return f"Комментарий от {self.user} к эксперименту {self.experiment.id}"