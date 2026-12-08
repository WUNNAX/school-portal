from django.contrib import admin
from django.urls import path, include
from students import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('accounts/', include('django.contrib.auth.urls')),

    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/grade/<int:student_id>/', views.add_grade, name='add_grade'),
    path('teacher/attendance/<int:student_id>/<str:status>/', views.mark_attendance, name='mark_attendance'),
    path('teacher/student/<int:student_id>/', views.student_profile, name='student_profile'),
    path('teacher/student/<int:student_id>/report/', views.student_report_pdf, name='student_report_pdf'),

    path('parent/', views.parent_dashboard, name='parent_dashboard'),
]

