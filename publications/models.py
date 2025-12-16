from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Publication(models.Model):
    class Status(models.TextChoices):
        IN_PREPARATION = 'in_preparation', _('В подготовке')
        SUBMITTED = 'submitted', _('Отправлена')
        UNDER_REVIEW = 'under_review', _('На рецензии')
        ACCEPTED = 'accepted', _('Принята')
        PUBLISHED = 'published', _('Опубликована')
        REJECTED = 'rejected', _('Отклонена')

    class PublicationType(models.TextChoices):
        JOURNAL_ARTICLE = 'journal_article', _('Статья в журнале')
        CONFERENCE_PAPER = 'conference_paper', _('Доклад на конференции')
        BOOK_CHAPTER = 'book_chapter', _('Глава в книге')
        PATENT = 'patent', _('Патент')
        THESIS = 'thesis', _('Диссертация')
        OTHER = 'other', _('Другое')

    title = models.CharField(_('Название'), max_length=500)
    authors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='publications',
        verbose_name=_('Авторы')
    )
    experiments = models.ManyToManyField(
        'experiments.Experiment',
        related_name='publications',
        verbose_name=_('Эксперименты'),
        blank=True
    )
    
    # Publication details
    publication_type = models.CharField(
        max_length=50,
        choices=PublicationType.choices,
        default=PublicationType.JOURNAL_ARTICLE,
        verbose_name=_('Тип публикации')
    )
    journal = models.CharField(_('Журнал/Конференция'), max_length=300, blank=True)
    conference = models.CharField(_('Конференция'), max_length=300, blank=True)
    year = models.IntegerField(_('Год публикации'))
    volume = models.CharField(_('Том'), max_length=50, blank=True)
    issue = models.CharField(_('Номер'), max_length=50, blank=True)
    pages = models.CharField(_('Страницы'), max_length=50, blank=True)
    
    # Identifiers
    doi = models.CharField(_('DOI'), max_length=200, blank=True, unique=True)
    issn = models.CharField(_('ISSN'), max_length=20, blank=True)
    isbn = models.CharField(_('ISBN'), max_length=20, blank=True)
    arxiv_id = models.CharField(_('arXiv ID'), max_length=50, blank=True)
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=Status.choices,
        default=Status.IN_PREPARATION,
        verbose_name=_('Статус')
    )
    
    # Files
    preprint_file = models.FileField(
        _('Препринт'),
        upload_to='publications/preprints/',
        null=True,
        blank=True
    )
    published_file = models.FileField(
        _('Опубликованная версия'),
        upload_to='publications/published/',
        null=True,
        blank=True
    )
    
    # Metadata
    abstract = models.TextField(_('Аннотация'), blank=True)
    keywords = models.TextField(_('Ключевые слова'), blank=True)
    citations_count = models.IntegerField(_('Количество цитирований'), default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_publications',
        verbose_name=_('Создана')
    )
    created_at = models.DateTimeField(_('Создана'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлена'), auto_now=True)

    class Meta:
        verbose_name = _('Публикация')
        verbose_name_plural = _('Публикации')
        ordering = ['-year', '-created_at']
        indexes = [
            models.Index(fields=['doi']),
            models.Index(fields=['status']),
            models.Index(fields=['year']),
        ]

    def __str__(self):
        return f"{self.title} ({self.year})"

    def get_authors_string(self):
        return ', '.join(str(author) for author in self.authors.all())

    def get_citation(self):
        authors = ', '.join(author.get_full_name() for author in self.authors.all())
        if self.journal:
            return f"{authors}. {self.title}. {self.journal}. {self.year}."
        return f"{authors}. {self.title}. {self.year}."


class Citation(models.Model):
    publication = models.ForeignKey(
        Publication,
        on_delete=models.CASCADE,
        related_name='citations_received'
    )
    cited_by = models.ForeignKey(
        Publication,
        on_delete=models.CASCADE,
        related_name='citations_made'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['publication', 'cited_by']
        verbose_name = _('Цитирование')
        verbose_name_plural = _('Цитирования')

    def __str__(self):
        return f"{self.cited_by} → {self.publication}"