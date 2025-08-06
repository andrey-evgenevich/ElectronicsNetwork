from django.db import models
from django.core.validators import MinValueValidator, EmailValidator, RegexValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class Contact(models.Model):
    email = models.EmailField(
        _('Email'),
        validators=[EmailValidator(message=_("Введите корректный email адрес"))],
        max_length=255,
        unique=True,
        help_text=_('Укажите действующий email адрес')
    )
    country = models.CharField(
        _('Страна'),
        max_length=100,
        help_text=_('Страна расположения')
    )
    city = models.CharField(
        _('Город'),
        max_length=100,
        help_text=_('Город расположения')
    )
    street = models.CharField(
        _('Улица'),
        max_length=100,
        help_text=_('Улица расположения')
    )
    house_number = models.CharField(
        _('Номер дома'),
        max_length=10,
        validators=[RegexValidator(
            regex=r'^[0-9а-яА-Я/-]+$',
            message=_("Номер дома может содержать цифры, буквы и знак /")
        )],
        help_text=_('Номер дома/строения')
    )

    class Meta:
        verbose_name = _('Контакт')
        verbose_name_plural = _('Контакты')
        ordering = ['country', 'city']

    def __str__(self):
        return f"{self.city}, {self.street} {self.house_number}"

class Product(models.Model):
    name = models.CharField(
        _('Название'),
        max_length=100,
        help_text=_('Наименование продукта')
    )
    model = models.CharField(
        _('Модель'),
        max_length=100,
        help_text=_('Модель/артикул продукта')
    )
    release_date = models.DateField(
        _('Дата выхода'),
        help_text=_('Дата выхода продукта на рынок')
    )

    class Meta:
        verbose_name = _('Продукт')
        verbose_name_plural = _('Продукты')
        ordering = ['-release_date', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['name', 'model'],
                name='unique_product_model'
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.model})"

class NetworkNode(models.Model):
    NODE_TYPES = (
        (0, _('Завод')),
        (1, _('Розничная сеть')),
        (2, _('Индивидуальный предприниматель')),
    )

    name = models.CharField(
        _('Название'),
        max_length=100,
        unique=True,
        help_text=_('Официальное название звена сети')
    )
    node_type = models.PositiveSmallIntegerField(
        _('Тип звена'),
        choices=NODE_TYPES,
        editable=False,
        help_text=_('Автоматически определяется при создании')
    )
    contact = models.OneToOneField(
        Contact,
        on_delete=models.CASCADE,
        verbose_name=_('Контактная информация'),
        help_text=_('Контактные данные звена сети')
    )
    products = models.ManyToManyField(
        Product,
        verbose_name=_('Продукты'),
        blank=True,
        help_text=_('Продукты, предлагаемые данным звеном сети')
    )
    supplier = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Поставщик'),
        help_text=_('Вышестоящее звено в сети поставок')
    )
    debt = models.DecimalField(
        _('Задолженность'),
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Задолженность перед поставщиком в рублях')
    )
    created_at = models.DateTimeField(
        _('Дата создания'),
        auto_now_add=True,
        help_text=_('Дата добавления звена в систему')
    )

    class Meta:
        verbose_name = _('Звено сети')
        verbose_name_plural = _('Звенья сети')
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                check=models.Q(debt__gte=0),
                name='debt_non_negative'
            ),
            models.UniqueConstraint(
                fields=['name', 'contact'],
                name='unique_node_contact'
            )
        ]

    def clean(self):
        if self.supplier and self.supplier == self:
            raise ValidationError(_('Звено сети не может быть своим собственным поставщиком'))
        if self.supplier and self.supplier.node_type == 2 and self.node_type == 2:
            raise ValidationError(_('ИП не может быть поставщиком для другого ИП'))

    def save(self, *args, **kwargs):
        if not self.pk:
            self.node_type = 0 if self.supplier is None else min(self.supplier.node_type + 1, 2)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_node_type_display()}: {self.name}"
