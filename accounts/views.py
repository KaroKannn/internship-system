from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST

from .forms import RegisterForm, InternshipRequestForm
from .models import CustomUser, InternshipRequest


def in_group(user, name):
    return user.groups.filter(name=name).exists()


def get_role(user):
    if user.is_superuser or in_group(user, 'Admin'):
        return 'Admin'
    if in_group(user, 'Lecturer'):
        return 'Lecturer'
    if in_group(user, 'Student'):
        return 'Student'
    return 'No role'


def is_lecturer(user):
    return user.is_superuser or in_group(user, 'Lecturer')


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# ---- Challenge B: registration ----
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created. Please log in.")
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


# ---- Challenge A: profile ----
@login_required
def profile(request):
    return render(request, 'accounts/profile.html', {'role': get_role(request.user)})


# ---- Challenge C: role-based dashboard ----
@login_required
def dashboard(request):
    role = get_role(request.user)
    ctx = {'role': role}
    if role == 'Student':
        ctx['my_requests'] = InternshipRequest.objects.filter(student=request.user)
    elif role == 'Lecturer':
        ctx['pending_count'] = InternshipRequest.objects.filter(status='PENDING').count()
    elif role == 'Admin':
        ctx['user_count'] = CustomUser.objects.count()
        ctx['request_count'] = InternshipRequest.objects.count()
    return render(request, 'accounts/dashboard.html', ctx)


# ---- Challenge D: internship requests ----
@login_required
def request_create(request):
    if not in_group(request.user, 'Student'):
        raise PermissionDenied
    form = InternshipRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.student = request.user
        obj.save()
        messages.success(request, "Internship request submitted.")
        return redirect('dashboard')
    return render(request, 'accounts/request_form.html', {'form': form})


@login_required
def lecturer_dashboard(request):
    if not is_lecturer(request.user):
        raise PermissionDenied
    internships = InternshipRequest.objects.select_related('student')
    return render(request, 'accounts/lecturer_dashboard.html', {'internships': internships})


@login_required
@require_POST
def review_request(request, pk):
    if not is_lecturer(request.user):
        raise PermissionDenied
    internship = get_object_or_404(InternshipRequest, pk=pk)
    decision = request.POST.get('decision')
    if decision not in ('APPROVED', 'REJECTED'):
        messages.error(request, "Invalid decision.")
    else:
        internship.status = decision
        internship.save()
        messages.success(request, f"Request #{internship.pk} marked {decision.lower()}.")
    return redirect('lecturer_dashboard')
