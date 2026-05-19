from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, DormitoryPDF, Employee, Message


@admin.register(DormitoryPDF)
class DormitoryPDFAdmin(admin.ModelAdmin):
    list_display = ['title', 'uploaded_at']


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'position']
    search_fields = ['full_name', 'position']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'employee', 'theme', 'created_at', 'has_reply']
    list_filter = ['theme', 'created_at', 'employee']
    search_fields = ['student__email', 'student__first_name', 'student__last_name', 'message']

    def has_reply(self, obj):
        return bool(obj.reply)

    has_reply.boolean = True
    has_reply.short_description = "Есть ответ"


class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'role', 'group_name', 'visa_expiry')
    list_filter = ('role',)
    search_fields = ('email', 'first_name', 'last_name')

    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'phone', 'patronymic', 'birth_date', 'country',
                       'passport_serial', 'passport_issue_date', 'passport_expiry',
                       'visa_expiry', 'group_name', 'student_id', 'faculty', 'profile_photo'),
        }),
    )


admin.site.register(User, CustomUserAdmin)