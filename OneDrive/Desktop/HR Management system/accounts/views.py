from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm

def register(request):
    """
    Handles new staff enrollment. 
    Redirects to dashboard if user is already signed in.
    """
    if request.user.is_authenticated:
        return redirect("dashboard")
        
    form = UserRegisterForm()
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}! Your corporate account has been initialized.")
            return redirect("dashboard")
        else:
            messages.error(request, "Enrollment failed. Please correct the errors below.")
    
    return render(request, "accounts/register.html", {"form": form})

def login_view(request):
    """
    Corporate Login Interface.
    Redirects to dashboard if session is already active.
    """
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        # Authenticate against Django's User model
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Access Granted. Welcome back, {user.username}.")
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid Credentials. Access Denied.")

    return render(request, "accounts/login.html")

@login_required
def dashboard(request):
    """
    Main System Hub. 
    Protected by @login_required to ensure only authorized staff can enter.
    """
    # Note: These values will be dynamic once your 'employees' and 'masters' apps are linked.
    context = {
        'total_employees': 47,
        'current_net_pay': "16,05,199",
        'balance_allotment': "1,88,78,33,616",
        'upcoming_retirements': 0
    }
    return render(request, "accounts/dashboard.html", context)

def logout_view(request):
    """
    Securely terminates the session and clears all cookies.
    """
    logout(request)
    messages.info(request, "Session terminated. You have been logged out securely.")
    return redirect("login")