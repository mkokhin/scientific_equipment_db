from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    class Role(models.TextChoices):
        RESEARCHER = 'researcher', _('Исследователь')
        OPERATOR = 'operator', _('Оператор оборудования')
        ADMIN = 'admin', _('Администратор')

    email = models.EmailField(_('email address'), unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.RESEARCHER
    )
    laboratory = models.CharField(_('Лаборатория'), max_length=200, blank=True)
    position = models.CharField(_('Должность'), max_length=100, blank=True)
    phone = models.CharField(_('Телефон'), max_length=20, blank=True)
    is_email_verified = models.BooleanField(_('Email подтвержден'), default=False)

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    def is_researcher(self):
        return self.role == self.Role.RESEARCHER

    def is_operator(self):
        return self.role == self.Role.OPERATOR

    def is_admin(self):
        return self.role == self.Role.ADMIN

    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')