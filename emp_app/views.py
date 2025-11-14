from django.shortcuts import render ,redirect , get_object_or_404
from admin_app.models import Employee 
from django.views.decorators.cache import never_cache
from emp_app.models import *
from .forms import *
from admin_app.models import Holiday
from decimal import Decimal ,ROUND_HALF_UP
from datetime import datetime, timedelta
from django.db.models.functions import ExtractYear, ExtractMonth
from calendar import month_name
from django.utils.dateparse import parse_duration
from django.utils import timezone
from django.utils.timezone import now





def staff_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if 'emp_id' not in request.session:
            return redirect('emp_login')
        return view_func(request, *args, **kwargs)
    return wrapper

def emp_login(request):
    if request.session.get('emp_id'):
        return redirect('emp_dashboard')  # Already logged in

    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        try:
            emp = Employee.objects.get(email=email, password=password)
            request.session['emp_id'] = emp.id
            return redirect('emp_dashboard')
        except Employee.DoesNotExist:
            return render(request, 'emp_login.html', {'error': 'Invalid email or password'})

    return render(request, 'emp_login.html')

@never_cache
def emp_dashboard(request):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)

    # 🎉 All employee birthdays
    all_employees = Employee.objects.all()
    birthday_events = []
    for e in all_employees:
        if e.dob:
            birthday_events.append({
                "title": f"{e.first_name} {e.last_name} 's Birthday",
                "start": e.dob.replace(year=datetime.now().year).strftime('%Y-%m-%d'),
                "color": "#ccdbfd"
            })

    # 🏝 Holidays (split by day)
    holiday_events = []
    holidays = Holiday.objects.all()
    for h in holidays:
        start_date = h.date_from
        end_date = h.date_to or h.date_from
        current_date = start_date
        while current_date <= end_date:
            holiday_events.append({
                "title": h.holiday_name,
                "start": current_date.strftime('%Y-%m-%d'),
                "color": "#fcbf49"
            })
            current_date += timedelta(days=1)

    # ✅ Approved Leaves of current employee (split by day)
    leave_events = []
    leaves = LeaveRequest.objects.filter(employee=emp, status="Approved")
    for l in leaves:
        start_date = l.date_from
        end_date = l.date_to or l.date_from
        current_date = start_date
        while current_date <= end_date:
            leave_events.append({
                "title": "My Leave",
                "start": current_date.strftime('%Y-%m-%d'),
                "color": "#c0dfa1"
            })
            current_date += timedelta(days=1)

    # Combine all
    calendar_events = birthday_events + holiday_events + leave_events

    return render(request, 'emp_dashboard.html', {
        'emp': emp,
        'events': calendar_events,
        'page_title': 'My Dashboard'
    })

@never_cache
def emp_logout(request):
    request.session.pop('emp_id', None)
    request.session.pop('is_employee', None)
    return redirect('emp_login')

@never_cache
def emp_holiday(request):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)
    holidays = Holiday.objects.all().order_by('-date_from')  # or .order_by('date_from') for ascending
    return render(request, 'emp_holiday.html', {'emp': emp, 'holidays': holidays, 'page_title': 'Holiday'})

def calculate_leave_balance(leaves, total_leave=Decimal(24)):
    used_leave = Decimal(0)

    for leave in leaves:
        if leave.status != 'Approved':
            continue

        current_day = leave.date_from
        end_day = leave.date_to

        while current_day <= end_day:
            if current_day == leave.date_from:
                from_time = leave.time_from or datetime.strptime("09:00", "%H:%M").time()
            else:
                from_time = datetime.strptime("09:00", "%H:%M").time()

            if current_day == leave.date_to:
                to_time = leave.time_to or datetime.strptime("18:00", "%H:%M").time()
            else:
                to_time = datetime.strptime("18:00", "%H:%M").time()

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

@never_cache
def emp_leaves(request):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)

    # default None
    selected_year = None
    selected_month = None

    if request.method == "POST":
        selected_year = request.POST.get('year')
        selected_month = request.POST.get('month')

    leaves = LeaveRequest.objects.filter(employee=emp)

    if selected_year:
        leaves = leaves.annotate(year=ExtractYear('date_from')).filter(year=selected_year)
    if selected_month:
        leaves = leaves.annotate(month=ExtractMonth('date_from')).filter(month=selected_month)

    leaves = leaves.order_by('-id')

    years = LeaveRequest.objects.filter(employee=emp).annotate(year=ExtractYear('date_from')).values('year').distinct()
    months = [(f"{i:02d}", month_name[i]) for i in range(1, 13)]

    remaining_leave = calculate_leave_balance(leaves)
    leave_balance_status = f"-{abs(remaining_leave)}" if remaining_leave < 0 else f"{round(remaining_leave, 1)}"

    for leave in leaves:
        leave.total_hours_formatted = format_total_hours(leave.total_hours)

    return render(request, 'emp_leaves.html', {
        'emp': emp,
        'page_title': 'My Leaves',
        'leaves': leaves,
        'leave_balance': leave_balance_status,
        'years': years,
        'months': months,
        'selected_year': selected_year,
        'selected_month': selected_month,
    })

@never_cache
def add_leave(request):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)
    leaves = LeaveRequest.objects.filter(employee=emp).order_by('-id')

    if request.method == 'POST':
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')
        time_from = request.POST.get('time_from')
        time_to = request.POST.get('time_to')
        reason = request.POST.get('reason')
        leave_type = request.POST.get('leave_type')
        total_hours = request.POST.get('total_hours')

        try:
            if ':' in total_hours:
                hours, minutes = total_hours.split(':')
                total_hours_decimal = round(int(hours) + int(minutes) / 60, 2)
            else:
                total_hours_decimal = float(total_hours)
        except:
            total_hours_decimal = 0.0

        if date_from and date_to and leave_type and reason:
            LeaveRequest.objects.create(
                employee=emp,
                date_from=date_from,
                date_to=date_to,
                time_from=time_from or None,
                time_to=time_to or None,
                reason=reason,
                leave_type=leave_type,
                total_hours=total_hours_decimal,
                status='Pending'
            )
            return redirect('add_leave')

    remaining_leave = calculate_leave_balance(leaves)
    leave_balance_status = f"-{abs(remaining_leave)}" if remaining_leave < 0 else f"{round(remaining_leave, 1)}"

    for leave in leaves:
        leave.total_hours_formatted = format_total_hours(leave.total_hours)

    return render(request, 'emp_leaves.html', {
        'emp': emp,
        'leaves': leaves,
        'leave_balance': leave_balance_status,
        'page_title': 'My Leaves',
    })

@never_cache    
def delete_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    if leave.status == 'Pending' and leave.employee.id == request.session.get('emp_id'):
        leave.delete()
    return redirect('emp_leaves')

@never_cache
def emp_salary(request):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)
    return render(request,'emp_salary.html', {'emp': emp,'page_title':'My Salary'})



@never_cache
def emp_work(request):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)

    # default None
    selected_year = None
    selected_month = None

    if request.method == 'POST' and 'filter' in request.POST:
        selected_year = request.POST.get('year')
        selected_month = request.POST.get('month')

    works = EmployeeWork.objects.filter(employee=emp)

    if selected_year:
        works = works.annotate(year=ExtractYear('date')).filter(year=selected_year)
    if selected_month:
        works = works.annotate(month=ExtractMonth('date')).filter(month=selected_month)

    works = works.order_by('-date')

    # Get distinct years from work records
    years = EmployeeWork.objects.filter(employee=emp).annotate(year=ExtractYear('date')).values('year').distinct()
    months = [(f"{i:02d}", month_name[i]) for i in range(1, 13)]

    if request.method == 'POST' and 'add' in request.POST:
        date = request.POST.get('date')
        project_name = request.POST.get('project_name')
        project_link = request.POST.get('project_link')
        description = request.POST.get('description')
        project_image = request.FILES.get('project_image')  # keep this if you use images

        EmployeeWork.objects.create(
            employee=emp,
            date=date,
            project_name=project_name,
            project_link=project_link,
            description=description,
            project_image=project_image
        )

        return redirect('emp_work')

    return render(request, 'emp_work.html', {
        'emp': emp,
        'works': works,
        'page_title': 'My Work',
        'years': years,
        'months': months,
        'selected_year': selected_year,
        'selected_month': selected_month,
    })


@never_cache
def emp_work_edit(request, work_id):
    emp_id = request.session.get('emp_id')
    emp = Employee.objects.get(id=emp_id)
    work = get_object_or_404(EmployeeWork, id=work_id, employee=emp)

    if request.method == 'POST':
        work.date = request.POST.get('date')
        work.project_name = request.POST.get('project_name')
        work.project_link = request.POST.get('project_link')
        work.description = request.POST.get('description')

        if request.FILES.get('project_image'):
            work.project_image = request.FILES.get('project_image')
        if request.FILES.get('document'):
            work.document = request.FILES.get('document')

        work.save()
        return redirect('emp_work')

@never_cache
def emp_time_tracker(request):
    emp_id = request.session.get('emp_id')
    if not emp_id:
        return redirect('login_view')

    try:
        emp = Employee.objects.get(id=emp_id)
    except Employee.DoesNotExist:
        request.session.flush()
        return redirect('login_view')

    today = timezone.now().date()
    log = TimeLog.objects.filter(emp=emp, date=today).first()  # Only fetch, don't create yet

    if request.method == "POST":
        action = request.POST.get('action')

        if action == "start_tracker":
            if not log:
                # Now create it only when starting tracker
                log = TimeLog.objects.create(emp=emp, date=today, start_tracker=now())
            elif not log.start_tracker:
                log.start_tracker = now()
                log.save()

        elif action == "end_tracker":
            if log and not log.end_tracker:
                log.end_tracker = now()

                total_str = request.POST.get("total_time")
                pause_str = request.POST.get("pause_time")
                work_str = request.POST.get("work_time")

                if total_str:
                    log.total_time = parse_duration(total_str)
                if pause_str:
                    log.pause_time = parse_duration(pause_str)
                if work_str:
                    log.work_time = parse_duration(work_str)

                log.save()

        return redirect('emp_time_tracker')

    return render(request, 'emp_time_tracker.html', {
        'emp': emp,
        'log': log,
        'page_title': 'My Work Tracker'
    })

@never_cache
def emp_time_tracker_history(request):
    emp_id = request.session.get('emp_id')
    if not emp_id:
        return redirect('login_view')

    try:
        emp = Employee.objects.get(id=emp_id)
    except Employee.DoesNotExist:
        request.session.flush()
        return redirect('login_view')

    history_logs = TimeLog.objects.filter(emp=emp).order_by('-date')

    return render(request, 'tracker_history.html', {
        'emp': emp,
        'logs': history_logs,
        'page_title': 'Work Tracker History'
    })
