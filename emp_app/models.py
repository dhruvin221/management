from django.db import models
from admin_app.models import Employee
from django.utils import timezone

class LeaveRequest(models.Model):
    LEAVE_TYPES = [
        ('sick', 'Sick Leave'),
        ('casual', 'Casual Leave'),
        ('emergency', 'Emergency Leave'),
        ('other', 'Other Leave'),
    ]
    STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)  
    date_from = models.DateField()
    date_to = models.DateField()
    time_from = models.TimeField()
    time_to = models.TimeField()
    reason = models.TextField()
    total_hours = models.DecimalField(max_digits=5, decimal_places=2)
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.employee.uname} - {self.leave_type}"
    

class EmployeeWork(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()
    project_name = models.CharField(max_length=255)
    project_link = models.URLField(blank=True, null=True)
    project_image = models.ImageField(upload_to='work/images/', blank=True, null=True)
    description = models.TextField()

    def __str__(self):
        return f"{self.project_name} - {self.employee.first_name}"
    
class TimeLog(models.Model):
    emp = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate) 
    start_tracker = models.DateTimeField(null=True, blank=True)
    end_tracker = models.DateTimeField(null=True, blank=True)
    total_time = models.DurationField(null=True, blank=True)
    pause_time = models.DurationField(null=True, blank=True)
    work_time = models.DurationField(null=True, blank=True)

    class Meta:
        unique_together = ('emp', 'date')