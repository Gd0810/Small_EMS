from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg
from django.db.models.functions import TruncMonth
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import EmployeeForm, AttendanceForm, ProjectForm, LoginForm
from .models import Employee, Attendance, Project


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request, data=request.POST or None)
    if form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard")

    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard(request):
    employees = Employee.objects.all()
    total_employees = employees.count()
    total_projects = Project.objects.count()
    attendance_today = Attendance.objects.filter(date=timezone.localdate()).count()

    departments = Employee.objects.values("department").annotate(count=Count("id")).order_by("department")
    dept_labels = [d["department"] for d in departments]
    dept_counts = [d["count"] for d in departments]

    attendance_status = Attendance.objects.values("status").annotate(count=Count("id")).order_by("status")
    attendance_labels = [a["status"] for a in attendance_status]
    attendance_counts = [a["count"] for a in attendance_status]

    project_status = Project.objects.values("status").annotate(count=Count("id")).order_by("status")
    project_labels = [p["status"] for p in project_status]
    project_counts = [p["count"] for p in project_status]

    avg_salary = Employee.objects.values("department").annotate(avg=Avg("salary")).order_by("department")
    salary_labels = [s["department"] for s in avg_salary]
    salary_values = [round(s["avg"] or 0, 2) for s in avg_salary]

    monthly_attendance = (
        Attendance.objects.annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(count=Count("id"))
        .order_by("month")
    )
    monthly_labels = [m["month"].strftime("%b %Y") for m in monthly_attendance if m["month"]]
    monthly_counts = [m["count"] for m in monthly_attendance if m["month"]]

    context = {
        "total_employees": total_employees,
        "total_projects": total_projects,
        "attendance_today": attendance_today,
        "dept_labels": dept_labels,
        "dept_counts": dept_counts,
        "attendance_labels": attendance_labels,
        "attendance_counts": attendance_counts,
        "project_labels": project_labels,
        "project_counts": project_counts,
        "salary_labels": salary_labels,
        "salary_values": salary_values,
        "monthly_labels": monthly_labels,
        "monthly_counts": monthly_counts,
    }
    return render(request, "dashboard.html", context)


@login_required
def employee_list(request):
    employees = Employee.objects.all().order_by("name")
    return render(request, "employee_list.html", {"employees": employees})


@login_required
def add_employee(request):
    form = EmployeeForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("employee_list")

    return render(request, "add_employee.html", {"form": form})


@login_required
def delete_employee(request, id):
    employee = get_object_or_404(Employee, id=id)
    employee.delete()
    return redirect("employee_list")


@login_required
def attendance_list(request):
    records = Attendance.objects.select_related("employee").all()
    return render(request, "attendance_list.html", {"records": records})


@login_required
def mark_attendance(request):
    form = AttendanceForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("attendance_list")

    return render(request, "mark_attendance.html", {"form": form})


@login_required
def project_list(request):
    projects = Project.objects.select_related("employee").all().order_by("deadline")
    return render(request, "project_list.html", {"projects": projects})


@login_required
def add_project(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("project_list")

    return render(request, "add_project.html", {"form": form})
