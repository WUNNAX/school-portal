from datetime import date
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q
from .models import Student, Result, Fee, Attendance


def home(request):
    query = request.GET.get('search', '')
    students = Student.objects.all()

    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(admission_number__icontains=query)
        )

    return render(request, 'home.html', {
        'students': students,
        'query': query
    })


@login_required
def teacher_dashboard(request):
    if not request.user.is_staff:
        return render(request, 'not_allowed.html')

    today = date.today()
    students = Student.objects.all()
    attendance = Attendance.objects.filter(date=today)

    total_students = students.count()
    present_today = attendance.filter(status='Present').count()
    absent_today = attendance.filter(status='Absent').count()
    late_today = attendance.filter(status='Late').count()

    outstanding_fees = sum(
        (fee.balance() for fee in Fee.objects.all()),
        start=0
    )

    query = request.GET.get('search', '')

    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(admission_number__icontains=query)
        )

    context = {
        'students': students,
        'total_students': total_students,
        'present_today': present_today,
        'absent_today': absent_today,
        'late_today': late_today,
        'outstanding_fees': outstanding_fees,
        'query': query,
        'today': today,
    }

    return render(request, 'teacher_dashboard.html', context)


@login_required
def add_grade(request, student_id):
    if not request.user.is_staff:
        return render(request, 'not_allowed.html')

    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        subject = request.POST.get('subject')
        score = request.POST.get('score')

        try:
            score = int(score)

            if not subject or not 0 <= score <= 100:
                raise ValueError

            Result.objects.create(
                student=student,
                subject=subject,
                score=score
            )

            messages.success(
                request,
                f'Grade added for {student.first_name}!'
            )
            return redirect('teacher_dashboard')

        except (ValueError, TypeError):
            messages.error(
                request,
                'Enter a valid subject and score between 0 and 100.'
            )

    return render(request, 'add_grade.html', {
        'student': student
    })


@login_required
@require_POST
def mark_attendance(request, student_id, status):
    if not request.user.is_staff:
        return render(request, 'not_allowed.html')

    if status not in ['Present', 'Absent', 'Late']:
        messages.error(request, 'Invalid attendance status.')
        return redirect('teacher_dashboard')

    student = get_object_or_404(Student, id=student_id)

    Attendance.objects.update_or_create(
        student=student,
        date=date.today(),
        defaults={'status': status}
    )

    messages.success(
        request,
        f'{student.first_name} marked as {status}.'
    )

    return redirect('teacher_dashboard')


@login_required
def student_profile(request, student_id):
    if not request.user.is_staff:
        return render(request, 'not_allowed.html')

    student = get_object_or_404(Student, id=student_id)

    results = student.results.all().order_by('-exam_date')
    attendance = student.attendance.all().order_by('-date')
    fees = student.fees.all()

    total_classes = attendance.count()
    present = attendance.filter(status='Present').count()
    absent = attendance.filter(status='Absent').count()
    late = attendance.filter(status='Late').count()

    average = 0
    if results.exists():
        average = sum(r.score for r in results) / results.count()

    total_due = sum((f.amount_due for f in fees), start=0)
    total_paid = sum((f.amount_paid for f in fees), start=0)
    balance = total_due - total_paid

    context = {
        'student': student,
        'results': results,
        'attendance': attendance,
        'fees': fees,
        'average': round(average, 2),
        'total_classes': total_classes,
        'present': present,
        'absent': absent,
        'late': late,
        'total_due': total_due,
        'total_paid': total_paid,
        'balance': balance,
    }

    return render(request, 'student_profile.html', context)


@login_required
def student_report_pdf(request, student_id):
    if not request.user.is_staff:
        return render(request, 'not_allowed.html')

    student = get_object_or_404(Student, id=student_id)

    results = student.results.all().order_by('subject')
    attendance = student.attendance.all().order_by('-date')
    fees = student.fees.all()

    scores = [result.score for result in results]
    average = sum(scores) / len(scores) if scores else 0

    present = attendance.filter(status='Present').count()
    absent = attendance.filter(status='Absent').count()
    late = attendance.filter(status='Late').count()

    total_due = sum((fee.amount_due for fee in fees), start=0)
    total_paid = sum((fee.amount_paid for fee in fees), start=0)
    balance = total_due - total_paid

    context = {
        'student': student,
        'results': results,
        'attendance': attendance,
        'fees': fees,
        'average': round(average, 2),
        'present': present,
        'absent': absent,
        'late': late,
        'total_due': total_due,
        'total_paid': total_paid,
        'balance': balance,
    }

    return render(request, 'student_report.html', context)


@login_required
def parent_dashboard(request):
    from .models import ParentProfile

    try:
        parent = request.user.parent_profile
    except ParentProfile.DoesNotExist:
        return render(request, 'not_allowed.html')

    students = parent.students.prefetch_related(
        'results',
        'attendance',
        'fees'
    ).all()

    return render(request, 'parent_dashboard.html', {
        'students': students
    })
