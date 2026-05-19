from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views, api_views

urlpatterns = [
    path('', views.main, name='main'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('register/', views.register, name='register'),
    path('send-message/', views.send_message, name='send_message'),
    path('dormitory/', views.dormitory, name='dormitory'),
    path('employees/', views.employees_page, name='employees'),
    path('medical_examination/', views.medical_examination, name='medical_examination'),
    path('entry_rules/', views.entry_rules, name='entry_rules'),
    path('important_Information/', views.important_Information, name='important_Information'),
    path('group-editor/', views.group_editor_list, name='group_editor_list'),
    path('group-editor/edit/<int:student_id>/', views.group_editor_edit, name='group_editor_edit'),
    path('employee/messages/', views.employee_messages, name='employee_messages'),
    path('employee/reply/<int:message_id>/', views.employee_reply, name='employee_reply'),
    path('visa-editor/', views.visa_editor_list, name='visa_editor_list'),
    path('visa-editor/edit/<int:student_id>/', views.visa_editor_edit, name='visa_editor_edit'),
    # path('api/login/', api_views.mobile_login, name='api_login'),
    # path('api/profile/', api_views.mobile_profile, name='api_profile'),
    # path('api/messages/', api_views.mobile_messages, name='api_messages'),
    # path('api/logout/', api_views.mobile_logout, name='api_logout'),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)