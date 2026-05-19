from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from .models import User, DormitoryPDF, Employee, Message
from .forms import StudentRegistrationForm, StudentProfileForm, GroupEditForm,VisaEditForm


def main(request):
    """Главная страница"""
    employees = Employee.objects.all()
    return render(request, 'international_students/main.html', {'employees': employees})


def employees_page(request):
    return render(request, 'international_students/employees.html')


def register(request):
    """Регистрация студента"""
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('profile')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = StudentRegistrationForm()

    return render(request, 'international_students/register.html', {'form': form})


def login_view(request):
    """Вход в систему"""
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        email = request.POST.get('username')
        password = request.POST.get('password')
        remember = request.POST.get('remember')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, 'Неверный email или пароль')
            return render(request, 'international_students/login.html')

        user = authenticate(request, username=user.username, password=password)

        if user is not None:
            auth_login(request, user)
            if not remember:
                request.session.set_expiry(0)
            messages.success(request, f'Добро пожаловать, {user.first_name or user.email}!')
            return redirect('profile')
        else:
            messages.error(request, 'Неверный email или пароль')

    return render(request, 'international_students/login.html')


def logout_view(request):
    """Выход из системы"""
    auth_logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('main')


@login_required
def profile(request):
    """Личный кабинет - перенаправление по ролям"""
    # Сотрудник  в кабинет сотрудника
    if request.user.role == 'employee':
        return redirect('employee_messages')

    # Редактор групп  в редактор групп
    if request.user.role == 'group_editor':
        return redirect('group_editor_list')

    # Редактор виз  в редактор виз
    if request.user.role == 'visa_editor':
        return redirect('visa_editor_list')

    # Студент  в студенческий профиль
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён')
            return redirect('profile')
    else:
        form = StudentProfileForm(instance=request.user)

    student_messages = Message.objects.filter(student=request.user).order_by('-created_at')
    unread_count = student_messages.filter(reply__isnull=False, is_read=False).count()

    return render(request, 'international_students/profile.html', {
        'form': form,
        'student_messages': student_messages,
        'unread_count': unread_count,
    })

@login_required
def send_message(request):
    """Отправка сообщения сотруднику"""
    if request.method == 'POST':
        employee_id = request.POST.get('employee_id')
        theme = request.POST.get('theme')
        message_text = request.POST.get('message')

        if not employee_id or not theme or not message_text:
            messages.error(request, 'Пожалуйста, заполните все поля')
            return redirect('main')

        if len(message_text.strip()) < 5:
            messages.error(request, 'Сообщение должно содержать не менее 5 символов')
            return redirect('main')

        try:
            employee = Employee.objects.get(id=employee_id)
        except Employee.DoesNotExist:
            messages.error(request, 'Сотрудник не найден')
            return redirect('main')

        Message.objects.create(
            student=request.user,
            employee=employee,
            theme=theme,
            message=message_text.strip()
        )

        messages.success(request,
                         f'Сообщение отправлено сотруднику {employee.full_name}! Ответ придёт в личный кабинет.')
        return redirect('main')

    return redirect('main')


def entry_rules(request):
    return render(request, 'international_students/entryRules.html')


def dormitory(request):
    pdf_files = DormitoryPDF.objects.all()
    return render(request, 'international_students/dormitory.html', {'pdf_files': pdf_files})


def important_Information(request):
    return render(request, 'international_students/important_Information.html')


def medical_examination(request):
    return render(request, 'international_students/medical_examination.html')


def is_group_editor(user):
    return user.role == 'group_editor'


@user_passes_test(is_group_editor)
def group_editor_list(request):
    students = User.objects.filter(role='student')
    return render(request, 'international_students/group_editor_list.html', {'students': students})


@user_passes_test(is_group_editor)
def group_editor_edit(request, student_id):
    student = get_object_or_404(User, id=student_id, role='student')
    if request.method == 'POST':
        form = GroupEditForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f'Группа студента {student.last_name} {student.first_name} изменена')
            return redirect('group_editor_list')
    else:
        form = GroupEditForm(instance=student)
    return render(request, 'international_students/group_editor_edit.html', {'form': form, 'student': student})


# ========== ПРОВЕРКА ПРАВ СОТРУДНИКА ==========

def is_employee(user):
    return user.is_authenticated and user.role == 'employee'


# ========== КАБИНЕТ СОТРУДНИКА ==========
@user_passes_test(is_employee, login_url='login')
def employee_messages(request):
    """Личный кабинет сотрудника - список сообщений"""
    employee_full_name = f"{request.user.last_name} {request.user.first_name}"

    try:
        employee = Employee.objects.get(full_name=employee_full_name)
    except Employee.DoesNotExist:
        employees = Employee.objects.filter(full_name__icontains=request.user.last_name)
        if employees.exists():
            employee = employees.first()
        else:
            messages.error(request, f'Ваш профиль "{employee_full_name}" не найден в списке сотрудников')
            return redirect('main')

    messages_list = Message.objects.filter(employee=employee).order_by('-created_at')

    context = {
        'messages': messages_list,
        'employee': employee,
        'unanswered_count': messages_list.filter(reply__isnull=True).count(),
        'total_count': messages_list.count(),
    }

    return render(request, 'international_students/employee_messages.html', context)


@user_passes_test(is_employee, login_url='login')
def employee_reply(request, message_id):
    """Ответ сотрудника на сообщение"""
    message = get_object_or_404(Message, id=message_id)

    employee_full_name = f"{request.user.last_name} {request.user.first_name}"
    if message.employee.full_name != employee_full_name and request.user.last_name not in message.employee.full_name:
        messages.error(request, 'Это сообщение не адресовано вам')
        return redirect('employee_messages')

    if request.method == 'POST':
        reply_text = request.POST.get('reply', '').strip()
        if reply_text:
            message.reply = reply_text
            message.reply_date = timezone.now()
            message.save()
            messages.success(request, 'Ответ отправлен студенту. Он увидит его в личном кабинете.')
            return redirect('employee_messages')
        else:
            messages.error(request, 'Пожалуйста, введите текст ответа')

    return render(request, 'international_students/employee_reply.html', {'message': message})


# ========== ПРОВЕРКА ПРАВ РЕДАКТОРА ВИЗ ==========
def is_visa_editor(user):
    """Проверка, является ли пользователь редактором виз"""
    return user.is_authenticated and user.role == 'visa_editor'


# ========== РЕДАКТОР ВИЗ ==========
@user_passes_test(is_visa_editor, login_url='login')
def visa_editor_list(request):
    """Список студентов для редактора виз"""
    students = User.objects.filter(role='student').order_by('last_name', 'first_name')
    return render(request, 'international_students/visa_editor_list.html', {'students': students})


@user_passes_test(is_visa_editor, login_url='login')
def visa_editor_edit(request, student_id):
    """Редактирование визы студента"""
    student = get_object_or_404(User, id=student_id, role='student')

    if request.method == 'POST':
        form = VisaEditForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f'Виза студента {student.last_name} {student.first_name} обновлена')
            return redirect('visa_editor_list')
    else:
        form = VisaEditForm(instance=student)

    return render(request, 'international_students/visa_editor_edit.html', {
        'form': form,
        'student': student
    })