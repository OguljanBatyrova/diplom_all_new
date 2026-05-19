# international_students/api_views.py
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import User, Message, Employee
import json


@csrf_exempt
@require_http_methods(["POST"])
def mobile_login(request):
    """API для входа с мобильного приложения"""
    email = request.POST.get('username')
    password = request.POST.get('password')

    if not email or not password:
        return JsonResponse({'error': 'Email and password required'}, status=400)

    user = authenticate(request, username=email, password=password)

    if user and user.role == 'student':
        auth_login(request, user)
        return JsonResponse({
            'success': True,
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role
        })

    return JsonResponse({'error': 'Invalid credentials'}, status=401)


@csrf_exempt
def mobile_profile(request):
    """API для получения профиля"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)

    user = request.user
    return JsonResponse({
        'id': user.id,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'patronymic': user.patronymic or '',
        'phone': user.phone or '',
        'birth_date': str(user.birth_date) if user.birth_date else '',
        'country': user.country or '',
        'passport_serial': user.passport_serial or '',
        'passport_issue_date': str(user.passport_issue_date) if user.passport_issue_date else '',
        'passport_expiry': str(user.passport_expiry) if user.passport_expiry else '',
        'visa_expiry': str(user.visa_expiry) if user.visa_expiry else '',
        'group_name': user.group_name or '',
        'student_id': user.student_id or '',
        'faculty': user.faculty or '',
        'profile_photo': user.profile_photo.url if user.profile_photo else '',
        'role': user.role
    })


@csrf_exempt
def mobile_messages(request):
    """API для получения сообщений студента"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)

    messages = Message.objects.filter(student=request.user).order_by('-created_at')

    data = []
    for msg in messages:
        data.append({
            'id': msg.id,
            'message': msg.message,
            'reply': msg.reply or '',
            'theme': msg.theme,
            'created_at': msg.created_at.isoformat(),
            'reply_date': msg.reply_date.isoformat() if msg.reply_date else '',
            'is_read': msg.is_read,
            'employee': {
                'id': msg.employee.id,
                'full_name': msg.employee.full_name,
                'position': msg.employee.position
            } if msg.employee else None
        })

    return JsonResponse(data, safe=False)


@csrf_exempt
def mobile_logout(request):
    """API для выхода"""
    auth_logout(request)
    return JsonResponse({'success': True})