from django.urls import path
from emp_app.views import *


urlpatterns = [
    path('',emp_login,name='emp_login'),
    path('my-dashboard/',emp_dashboard,name='emp_dashboard'),
    path('my-leaves/',emp_leaves,name='emp_leaves'),
    path('my-salary/',emp_salary,name='emp_salary'),
    path('my-tracker/',emp_time_tracker,name='emp_time_tracker'),
    path('my-work/',emp_work,name='emp_work'),
    path('holiday/',emp_holiday,name='emp_holiday'),
    path('logout/',emp_logout,name='emp_logout'),
    path('add-leave/',add_leave,name='add_leave'),
    path('leave-delete/<int:leave_id>/', delete_leave, name='delete_leave'),
    path('emp/work/edit/<int:work_id>/', emp_work_edit, name='emp_work_edit'),
    path('emp/time-tracker/history/', emp_time_tracker_history, name='emp_time_tracker_history'),

    
]
