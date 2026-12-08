from django.conf import settings
from django.db import models


class Student(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    admission_number = models.CharField(max_length=20, unique=True)
    grade_level = models.IntegerField()
    date_enrolled = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    subject = models.CharField(max_length=50)
    score = models.IntegerField()
    exam_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.first_name} - {self.subject}: {self.score}%"


class Fee(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fees')
    term = models.CharField(max_length=50)
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def balance(self):
        return self.amount_due - self.amount_paid

    def is_paid(self):
        return self.balance() <= 0

    def __str__(self):
        return f"{self.student.first_name} - {self.term}"


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.student.first_name} - {self.date} - {self.status}"


class ParentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='parent_profile'
    )
    students = models.ManyToManyField(
        Student,
        related_name='parents',
        blank=True
    )

    def __str__(self):
        return f"Parent account: {self.user.username}"
