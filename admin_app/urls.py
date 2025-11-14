# urls.py
from django.urls import path
from admin_app.views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', admin_login, name='admin_login'),
    path('dashboard/', admin_dashboard, name='admin_dashboard'),
    path('admin-logout/', admin_logout, name='admin_logout'),
    path('employee/', employee, name='employee'),
    path('holiday/', holiday, name='holiday'),
    path('salary/', salary, name='salary'),
    path('tracker/', tracker, name='tracker'),
    path('work/', work, name='work'),
    path('add_emp/',add_emp,name='add_emp'),
    path('edit-employee/<int:id>/', edit_emp, name='edit_emp'),
    path('delete-employee/<int:id>/', delete_emp, name='delete_emp'),
    path('admin_leave/', admin_leave, name='admin_leave'),
    path('admin-update/<int:leave_id>/<str:status>/', update_leave_status, name='update_leave_status'),
    path('admin-edit/<int:leave_id>/', edit_emp_leave, name='edit_emp_leave'),
    path('admin-delete<int:leave_id>/', delete_emp_leave, name='delete_emp_leave'),
    path('admin/holidays/add/', add_holiday, name='add_holiday'),
    path('admin/holidays/edit/<int:id>/', edit_holiday, name='edit_holiday'),
    path('admin/holidays/delete/<int:id>/', delete_holiday, name='delete_holiday'),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
