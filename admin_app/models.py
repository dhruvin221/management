from django.db import models

# Create your models here.
class Employee(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    STATUS_CHOICES = [('Active', 'Active'), ('Inactive', 'Inactive')]

    profile_picture = models.ImageField(upload_to='staff/profile/')
    document = models.FileField(upload_to='staff/documents/')
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    father_name = models.CharField(max_length=20)
    mother_name = models.CharField(max_length=20)
    dob = models.DateField()
    email = models.EmailField()
    address = models.TextField()
    phone = models.CharField(max_length=15)
    father_phone = models.CharField(max_length=15)
    mother_phone = models.CharField(max_length=15)
    husband_phone = models.CharField(max_length=15, blank=True, null=True)
    wife_phone = models.CharField(max_length=15, blank=True, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    type = models.CharField(max_length=50)
    salary = models.FloatField()
    position = models.CharField(max_length=100)
    role = models.CharField(max_length=50)
    uname = models.CharField(max_length=50, unique=True ,null=True, blank=True)
    password = models.CharField(max_length=128)
    joining_date = models.DateField()
    office_leave = models.DateField()
    total_leave = models.IntegerField()
    resign_reason = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    def __str__(self):
        return self.first_name + ' ' + self.last_name
    
class Holiday(models.Model):
    holiday_name = models.CharField(max_length=100)
    date_from = models.DateField()
    date_to = models.DateField()
    
    def __str__(self):
        return self.holiday_name