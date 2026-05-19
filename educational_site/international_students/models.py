from django.db import models
from django.contrib.auth.models import AbstractUser
from django_countries.fields import CountryField


class User(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Студент'),
        ('employee', 'Сотрудник'),
        ('group_editor', 'Редактор групп'),
        ('visa_editor', 'Редактор виз'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',
        verbose_name="Роль"
    )

    # Профиль
    phone = models.CharField(max_length=17, blank=True, verbose_name="Телефон")
    patronymic = models.CharField(max_length=100, blank=True, null=True, verbose_name="Отчество")
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    country = CountryField(blank=True, verbose_name="Страна")

    # Паспортные данные
    passport_serial = models.CharField(max_length=20, blank=True, verbose_name="Серия и номер паспорта")
    passport_issue_date = models.DateField(null=True, blank=True, verbose_name="Дата выдачи")
    passport_expiry = models.DateField(null=True, blank=True, verbose_name="Срок действия паспорта")

    # Учебные данные
    visa_expiry = models.DateField(null=True, blank=True, verbose_name="Срок действия визы")
    group_name = models.CharField(max_length=20, blank=True, verbose_name="Группа")
    student_id = models.CharField(max_length=20, blank=True, verbose_name="Номер студенческого")
    faculty = models.CharField(max_length=200, blank=True, verbose_name="Факультет")
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True, verbose_name="Фото")

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.role})"


class Employee(models.Model):
    """Модель сотрудника деканата"""
    full_name = models.CharField(max_length=200, unique=True, verbose_name="ФИО")
    position = models.CharField(max_length=200, verbose_name="Должность")

    def __str__(self):
        return f"{self.full_name} ({self.position})"

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"


class Message(models.Model):
    THEME_CHOICES = [
        ('visa', 'Визовые вопросы'),
        ('migration', 'Миграционный учёт'),
        ('medical', 'Медицинское обслуживание'),
        ('study', 'Учебный процесс'),
        ('dormitory', 'Проживание'),
        ('other', 'Другое'),
    ]

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name="Студент"
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='messages',
        null=True,
        blank=True,
        verbose_name="Сотрудник"
    )

    theme = models.CharField(max_length=50, choices=THEME_CHOICES, verbose_name="Тема")
    message = models.TextField(verbose_name="Сообщение")
    reply = models.TextField(blank=True, null=True, verbose_name="Ответ")
    reply_date = models.DateTimeField(blank=True, null=True, verbose_name="Дата ответа")
    is_read = models.BooleanField(default=False, verbose_name="Прочитано студентом")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата отправки")

    def __str__(self):
        if self.employee:
            return f"Message #{self.id}: {self.student.email} → {self.employee.full_name}"
        else:
            return f"Message #{self.id}: {self.student.email} → (сотрудник не указан)"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class DormitoryPDF(models.Model):
    title = models.CharField(max_length=200, verbose_name="Имя файла")
    file = models.FileField(upload_to='dormitory/pdfs/', verbose_name="PDF файл")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
