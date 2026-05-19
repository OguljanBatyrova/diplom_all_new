from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import User
from django.core.validators import validate_image_file_extension

class StudentRegistrationForm(UserCreationForm):
    """Форма для регистрации студента."""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Пользователь с таким email уже существует.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.role = 'student'
        if commit:
            user.save()
        return user


class StudentProfileForm(forms.ModelForm):
    profile_photo = forms.FileField(
        label='Фото профиля',
        required=False,
        validators=[validate_image_file_extension],
        widget=forms.FileInput(attrs={
            'accept': 'image/*'
        })
    )

    FACULTY_CHOICES = [
        ('', 'Выберите факультет'),
        ('Факультет электроники и вычислительной техники', 'Факультет электроники и вычислительной техники'),
        ('Факультет экономики и управления', 'Факультет экономики и управления'),
        ('Факультет автомобильного транспорта', 'Факультет автомобильного транспорта'),
        ('Факультет технологии конструкционных материалов', 'Факультет технологии конструкционных материалов'),
        ('Химико-технологический факультет', 'Химико-технологический факультет'),
        ('Факультет технологии пищевых производств', 'Факультет технологии пищевых производств'),
        ('Факультет подготовки инженерных кадров', 'Факультет подготовки инженерных кадров'),
        ('Факультет автоматизированных систем, транспорта и вооружений', 'Факультет автоматизированных систем, транспорта и вооружений'),
        ('Факультет архитектуры и градостроительного развития', 'Факультет архитектуры и градостроительного развития'),
        ('Факультет строительства и жилищно-коммунального хозяйства', 'Факультет строительства и жилищно-коммунального хозяйства'),
        ('Факультет транспортных, инженерных систем и техносферной безопасности', 'Факультет транспортных, инженерных систем и техносферной безопасности'),
    ]

    faculty = forms.ChoiceField(choices=FACULTY_CHOICES, required=False, label="Факультет")

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'patronymic', 'birth_date',
                  'phone', 'country', 'passport_serial', 'passport_issue_date',
                  'passport_expiry', 'student_id', 'faculty', 'profile_photo']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'passport_issue_date': forms.DateInput(attrs={'type': 'date'}),
            'passport_expiry': forms.DateInput(attrs={'type': 'date'}),
        }


class GroupEditForm(forms.ModelForm):
    """Форма для редактора групп. Содержит только поле 'group_name'."""
    class Meta:
        model = User
        fields = ['group_name']
        labels = {'group_name': 'Номер группы'}


class VisaEditForm(forms.ModelForm):
    """Форма для редактора виз. Содержит только поле 'visa_expiry'."""
    class Meta:
        model = User
        fields = ['visa_expiry']
        widgets = {'visa_expiry': forms.DateInput(attrs={'type': 'date'})}
        labels = {'visa_expiry': 'Дата окончания визы'}