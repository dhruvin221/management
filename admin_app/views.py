from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import  user_passes_test
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.views.decorators.cache import never_cache
from django.contrib.auth import logout as auth_logout
from .models import Employee , Holiday
from emp_app.models import LeaveRequest , EmployeeWork , TimeLog
from emp_app.forms import *
from datetime import date
from calendar import monthrange
from decimal import Decimal , ROUND_HALF_UP
from django.utils import timezone
from django.db.models.functions import ExtractYear, ExtractMonth
from calendar import month_name
from datetime import datetime, timedelta



def is_admin(user):
    return user.is_authenticated and user.is_superuser

def admin_login(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user and user.is_superuser:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not a superuser.')

    return render(request, 'admin_login.html')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def admin_logout(request):
    # Preserve employee session data before logout
    emp_id = request.session.get('emp_id')
    is_employee = request.session.get('is_employee')

    # Perform Django logout (clears session)
    auth_logout(request)

    # Restore employee session keys
    if emp_id:
        request.session['emp_id'] = emp_id
    if is_employee:
        request.session['is_employee'] = is_employee

    return redirect('admin_login')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('admin_login')

    # Birthdays
    birthday_events = []
    for emp in Employee.objects.all():
        if emp.dob:
            birthday_events.append({
                "title": f"{emp.first_name} {emp.last_name}'s Birthday",
                "start": emp.dob.replace(year=datetime.now().year).strftime('%Y-%m-%d'),
                "color": "#ccdbfd"
            })

    # Holidays
    holiday_events = []
    for h in Holiday.objects.all():
        start = h.date_from
        end = h.date_to or h.date_from
        while start <= end:
            holiday_events.append({
                "title": h.holiday_name,
                "start": start.strftime('%Y-%m-%d'),
                "color": "#fcbf49"
            })
            start += timedelta(days=1)

    # Leaves
    leave_events = []
    for l in LeaveRequest.objects.filter(status="Approved"):
        start = l.date_from
        end = l.date_to or l.date_from
        while start <= end:
            leave_events.append({
                "title": f"{l.employee.first_name} {l.employee.last_name} - Leave",
                "start": start.strftime('%Y-%m-%d'),
                "color": "#c0dfa1"
            })
            start += timedelta(days=1)

    # Combine
    calendar_events = birthday_events + holiday_events + leave_events

    return render(request, 'admin_dashboard.html', {
        'events': calendar_events,
        'page_title': 'Dashboard'
    })



@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def add_emp(request):
    if request.method == 'POST':
        try:
            data = request.POST
            files = request.FILES

            Employee.objects.create(
                profile_picture=files.get('profile_picture'),
                document=files.get('document'),
                first_name=data.get('first_name'),
                last_name=data.get('last_name'),
                father_name=data.get('father_name'),
                mother_name=data.get('mother_name'),
                dob=data.get('dob'),
                email=data.get('email'),
                address=data.get('address'),
                phone=data.get('phone'),
                father_phone=data.get('father_phone'),
                mother_phone=data.get('mother_phone'),
                husband_phone=data.get('husband_phone'),
                wife_phone=data.get('wife_phone'),
                gender=data.get('gender'),
                type=data.get('type'),
                salary=data.get('salary'),
                position=data.get('position'),
                role=data.get('role'),
                uname=data.get('uname'),
                password=data.get('password'),  # optional: hash this
                joining_date=data.get('joining_date'),
                office_leave=data.get('office_leave'),
                total_leave=data.get('total_leave'),
                resign_reason=data.get('resign_reason'),
                status=data.get('status')
            )
            messages.success(request, 'Employee added successfully.')
            return redirect('employee')
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")

    return render(request, 'add_staff.html',{'page_title': 'Add Employee'})

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def employee(request):
    employees = Employee.objects.all()
    return render(request,'employee.html',{'page_title': 'Employees','employees':employees})

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def edit_emp(request, id):
    emp = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        try:
            data = request.POST
            files = request.FILES

            emp.first_name = data.get('first_name')
            emp.last_name = data.get('last_name')
            emp.father_name = data.get('father_name')
            emp.mother_name = data.get('mother_name')
            emp.dob = data.get('dob')
            emp.email = data.get('email')
            emp.address = data.get('address')
            emp.phone = data.get('phone')
            emp.father_phone = data.get('father_phone')
            emp.mother_phone = data.get('mother_phone')
            emp.husband_phone = data.get('husband_phone')
            emp.wife_phone = data.get('wife_phone')
            emp.gender = data.get('gender')
            emp.type = data.get('type')
            emp.salary = data.get('salary')
            emp.position = data.get('position')
            emp.role = data.get('role')
            emp.uname = data.get('uname')
            emp.password = data.get('password')  # Optional: hash this
            emp.joining_date = data.get('joining_date')
            emp.office_leave = data.get('office_leave')
            emp.total_leave = data.get('total_leave')
            emp.resign_reason = data.get('resign_reason')
            emp.status = data.get('status')

            if files.get('profile_picture'):
                emp.profile_picture = files.get('profile_picture')
            if files.get('document'):
                emp.document = files.get('document')

            emp.save()
            messages.success(request, 'Employee updated successfully.')
            return redirect('employee')

        except Exception as e:
            messages.error(request, f"Error updating employee: {str(e)}")

    return render(request, 'add_staff.html', {
        'employee': emp,
        'page_title': 'Edit Employee',
        'is_edit': True
    })

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def delete_emp(request,id):
    emp = get_object_or_404(Employee,id=id)
    emp.delete()
    return redirect('employee')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def holiday(request):
    holidays = Holiday.objects.all().order_by('-date_from')
    return render(request, 'holiday.html', {'page_title': 'Holidays', 'holidays': holidays})

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def add_holiday(request):
    if request.method == "POST":
        name = request.POST.get("holiday_name")
        date_from = request.POST.get("date_from")
        date_to = request.POST.get("date_to")
        Holiday.objects.create(holiday_name=name, date_from=date_from, date_to=date_to)
    return redirect('holiday')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def edit_holiday(request, id):
    holiday = get_object_or_404(Holiday, id=id)
    if request.method == "POST":
        holiday.holiday_name = request.POST.get("holiday_name")
        holiday.date_from = request.POST.get("date_from")
        holiday.date_to = request.POST.get("date_to")
        holiday.save()
    return redirect('holiday')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def delete_holiday(request, id):
    holiday = get_object_or_404(Holiday, id=id)
    if request.method == "POST":
        holiday.delete()
    return redirect('holiday')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def admin_leave(request):
    leaves = LeaveRequest.objects.all().order_by('-date_from')

    selected_employee_id = None
    selected_year = None
    selected_month = None

    if request.method == 'POST' and 'filter' in request.POST:
        selected_employee_id = request.POST.get('employee_id')
        selected_year = request.POST.get('year')
        selected_month = request.POST.get('month')

        if selected_employee_id:
            leaves = leaves.filter(employee__id=selected_employee_id)

        if selected_year:
            leaves = leaves.annotate(year=ExtractYear('date_from')).filter(year=selected_year)

        if selected_month:
            leaves = leaves.annotate(month=ExtractMonth('date_from')).filter(month=selected_month)

    # ✅ Use current year for dynamic year list
    current_year = date.today().year
    years = list(range(2022, current_year + 1))
    months = [(f"{i:02d}", month_name[i]) for i in range(1, 13)]
    employees = Employee.objects.all()

    return render(request, 'admin_leave.html', {
        'page_title': 'Leaves',
        'leaves': leaves,
        'years': years,
        'months': months,
        'employees': employees,
        'selected_employee_id': selected_employee_id,
        'selected_year': selected_year,
        'selected_month': selected_month,
    })


@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def update_leave_status(request, leave_id, status):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    if status in ['Approved', 'Rejected']:
        leave.status = status
        leave.save()
    return redirect('admin_leave')

def calculate_leave_balance(leaves, total_leave=Decimal(24)):
    used_leave = Decimal(0)

    for leave in leaves:
        if leave.status != 'Approved':
            continue

        current_day = leave.date_from
        end_day = leave.date_to

        while current_day <= end_day:
            from_time = leave.time_from if current_day == leave.date_from else datetime.strptime("09:00", "%H:%M").time()
            to_time = leave.time_to if current_day == leave.date_to else datetime.strptime("18:00", "%H:%M").time()

            start_dt = datetime.combine(current_day, from_time)
            end_dt = datetime.combine(current_day, to_time)

            if end_dt <= start_dt:
                current_day += timedelta(days=1)
                continue

            lunch_start = datetime.combine(current_day, datetime.strptime("13:00", "%H:%M").time())
            lunch_end = datetime.combine(current_day, datetime.strptime("14:00", "%H:%M").time())

            total_minutes = (end_dt - start_dt).total_seconds() / 60
            if start_dt < lunch_end and end_dt > lunch_start:
                total_minutes -= 60

            hours = Decimal(total_minutes / 60).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

            if hours <= 2:
                deduction = Decimal(0)
            elif hours <= 4:
                deduction = Decimal('0.5')
            else:
                deduction = Decimal(1)

            used_leave += deduction
            current_day += timedelta(days=1)

    return total_leave - used_leave

def format_total_hours(decimal_hours):
    hours = int(decimal_hours)
    minutes = round((decimal_hours - hours) * 60)
    return f"{hours}h {minutes}m"

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def edit_emp_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    emp = leave.employee
    leaves = LeaveRequest.objects.filter(employee=emp).exclude(id=leave.id).order_by('-id')

    if request.method == 'POST':
        leave.reason = request.POST.get('reason')
        leave.date_from = request.POST.get('date_from') or None
        leave.date_to = request.POST.get('date_to') or None
        leave.time_from = request.POST.get('time_from') or None
        leave.time_to = request.POST.get('time_to') or None

        total_hours = request.POST.get('total_hours')
        try:
            if ':' in total_hours:
                h, m = map(int, total_hours.split(':'))
                total_hours_decimal = round(h + m / 60, 2)
            else:
                total_hours_decimal = float(total_hours)
        except:
            total_hours_decimal = 0.0

        leave.total_hours = total_hours_decimal
        leave.status = request.POST.get('status')
        leave.save()
        return redirect('admin_leave')

    remaining_leave = calculate_leave_balance(leaves)
    leave_balance_status = f"-{abs(remaining_leave)}" if remaining_leave < 0 else f"{round(remaining_leave, 1)}"

    for l in leaves:
        l.total_hours_formatted = format_total_hours(l.total_hours)
    leave.total_hours_formatted = format_total_hours(leave.total_hours)

    return render(request, 'edit_emp_leave.html', {
        'leave': leave,
        'leaves': leaves,
        'emp': emp,
        'leave_balance': leave_balance_status,
        'page_title': 'Edit Leave',
    })
    

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def delete_emp_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    leave.delete()
    return redirect('admin_leave')

@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def salary(request):
    today = date.today()
    current_year = today.year
    selected_month = int(request.POST.get('month') or today.month)
    selected_year = int(request.POST.get('year') or today.year)
    selected_employee_id = request.POST.get('employee_id')

    start_month = date(selected_year, selected_month, 1)
    end_day = monthrange(selected_year, selected_month)[1]
    end_month = date(selected_year, selected_month, end_day)

    all_employees = Employee.objects.all()
    employees = all_employees

    if selected_employee_id:
        employees = employees.filter(id=selected_employee_id)

    salary_data = []

    for emp in employees:
        # Skip salary calculation if employee joined after this month
        if emp.joining_date > end_month:
            continue

        approved_leaves = LeaveRequest.objects.filter(
            employee=emp,
            status='Approved',
            date_from__lte=end_month,
            date_to__gte=start_month,
        )

        used_leave = Decimal(0)

        for leave in approved_leaves:
            current_day = max(leave.date_from, start_month)
            leave_end_day = min(leave.date_to, end_month)

            while current_day <= leave_end_day:
                from_time = leave.time_from if current_day == leave.date_from else datetime.strptime("09:00", "%H:%M").time()
                to_time = leave.time_to if current_day == leave.date_to else datetime.strptime("18:00", "%H:%M").time()

                start_dt = datetime.combine(current_day, from_time)
                end_dt = datetime.combine(current_day, to_time)

                if end_dt <= start_dt:
                    current_day += timedelta(days=1)
                    continue

                lunch_start = datetime.combine(current_day, datetime.strptime("13:00", "%H:%M").time())
                lunch_end = datetime.combine(current_day, datetime.strptime("14:00", "%H:%M").time())

                total_minutes = (end_dt - start_dt).total_seconds() / 60
                if start_dt < lunch_end and end_dt > lunch_start:
                    total_minutes -= 60

                hours = Decimal(total_minutes / 60).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

                if hours <= 2:
                    deduction = Decimal(0)
                elif hours <= 4:
                    deduction = Decimal('0.5')
                else:
                    deduction = Decimal(1)

                used_leave += deduction
                current_day += timedelta(days=1)

        monthly_salary = Decimal(emp.salary)
        days_in_month = Decimal(monthrange(selected_year, selected_month)[1])
        per_day_salary = (monthly_salary / days_in_month).quantize(Decimal("0.01"))

        if used_leave <= 2:
            unused_leave = Decimal(2) - used_leave
            deduction = Decimal(0)
            extra_payment = unused_leave * per_day_salary
        else:
            excess_leave = used_leave - Decimal(2)
            deduction = excess_leave * per_day_salary
            extra_payment = Decimal(0)

        final_salary = (monthly_salary + extra_payment - deduction).quantize(Decimal("0.01"))
        

        salary_data.append({
            'employee': emp,
            'monthly_salary': monthly_salary,
            'used_leave': float(used_leave),
            'unused_leave': float(max(0, 2 - used_leave)),
            'excess_leave': float(max(0, used_leave - 2)),
            'extra_payment': extra_payment,
            'deduction': deduction,
            'final_salary': final_salary,
        })

    return render(request, 'salary.html', {
        'salary_data': salary_data,
        'employees': all_employees,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'selected_employee_id': int(selected_employee_id) if selected_employee_id else '',
        'months': [(i, month_name[i]) for i in range(1, 13)],
        'years': list(range(2022, current_year + 1)),
        'selected_month_name': month_name[selected_month],
        'page_title': 'Salary Records',
        'show_salary': bool(salary_data),
    })



@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def tracker(request):

    employees = Employee.objects.all()
    tracker_data = TimeLog.objects.select_related('emp').order_by('-date')

    selected_employee_id = request.POST.get('employee_id')
    selected_year = request.POST.get('year')
    selected_month = request.POST.get('month')

    if selected_employee_id:
        tracker_data = tracker_data.filter(emp_id=selected_employee_id)

    if selected_year:
        tracker_data = tracker_data.filter(date__year=selected_year)

    if selected_month:
        tracker_data = tracker_data.filter(date__month=selected_month)

    current_year = date.today().year
    return render(request, 'tracker.html', {
        'page_title': 'Time Tracker',
        'tracker_data': tracker_data,
        'employees': employees,
        'selected_employee_id': selected_employee_id or '',
        'selected_year': selected_year or '',
        'selected_month': selected_month or '',
        'months': [(i, month_name[i]) for i in range(1, 13)],
        'years': list(range(2022, current_year + 1)),
    })



@user_passes_test(is_admin, login_url='/admin_panel/')
@never_cache
def work(request):

    employees = Employee.objects.all()
    works = EmployeeWork.objects.select_related('employee').order_by('-date')

    selected_employee_id = request.POST.get('employee_id')
    selected_year = request.POST.get('year')
    selected_month = request.POST.get('month')

    if selected_employee_id:
        works = works.filter(employee_id=selected_employee_id)

    if selected_year:
        works = works.filter(date__year=selected_year)

    if selected_month:
        works = works.filter(date__month=selected_month)
    current_year = date.today().year

    return render(request, 'work.html', {
        'works': works,
        'employees': employees,
        'selected_employee_id': int(selected_employee_id) if selected_employee_id else '',
        'selected_year': int(selected_year) if selected_year else '',
        'selected_month': int(selected_month) if selected_month else '',
        'months': [(i, month_name[i]) for i in range(1, 13)],
        'years': list(range(2022, current_year + 1)),
        'page_title': 'Works',
    })
