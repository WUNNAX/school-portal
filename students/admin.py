from django.contrib import admin
from .models import Student, Result, Fee, Attendance, ParentProfile


class ResultInline(admin.TabularInline):
    model = Result
    extra = 1


class FeeInline(admin.TabularInline):
    model = Fee
    extra = 1


class AttendanceInline(admin.TabularInline):
    model = Attendance
    extra = 1


class StudentAdmin(admin.ModelAdmin):
    inlines = [ResultInline, FeeInline, AttendanceInline]
    list_display = ('first_name', 'last_name', 'admission_number', 'grade_level')
    search_fields = ('first_name', 'last_name', 'admission_number')


class ParentProfileAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__username', 'user__email')
    filter_horizontal = ('students',)


admin.site.register(Student, StudentAdmin)
admin.site.register(ParentProfile, ParentProfileAdmin)
