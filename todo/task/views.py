from django.shortcuts import redirect, render
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout

from . import models

# Create your views here.


def signup(request):
    if request.method == 'POST':
        # Handle form submission logic here
        username = request.POST.get('user_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        # You would typically save the user to the database here 
        print(f"Username: {username}, Email: {email}, Password: {password}")
        
        signup_User = User.objects.create_user(username=username, email=email, password=password)
        signup_User.save()
        return redirect('login')  # Redirect to login page after successful signup
        
    return render(request, 'signup.html')

def login(request):
    
    if request.method == 'POST':
        # Handle login form submission logic here
        email = request.POST.get('email')
        password = request.POST.get('password')
        # You would typically authenticate the user here
        print(f"Email: {email}, Password: {password}")
        # Try to allow login using email: find the user with this email and authenticate by username
        login_User = None
        try:
            user_obj = User.objects.filter(email=email).first()
            if user_obj:
                login_User = authenticate(request, username=user_obj.username, password=password)
        except Exception as e:
            print("Error looking up user by email:", e)

        if login_User is not None:
            auth_login(request, login_User)
            return redirect('todo')  # Redirect to home page after successful login
        else:
            print("Invalid credentials")
    return render(request, 'login.html')
def todo(request):
    # Require authentication
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Handle task creation on POST
    if request.method == 'POST':
        task_title = request.POST.get('task')
        if task_title and task_title.strip():  # Only save if task is not empty
            task_obj = models.Todo(title=task_title, user=request.user)
            task_obj.save()
            print(f"Task created: {task_title}")
    
    # Fetch all todos for the current user
    user_todos = models.Todo.objects.filter(user=request.user).order_by('-date')
    
    context = {'todos': user_todos}
    return render(request, 'todo.html', context)


def edit_task(request, task_id):
    """Edit an existing task"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    try:
        task = models.Todo.objects.get(srno=task_id, user=request.user)
    except models.Todo.DoesNotExist:
        return redirect('todo')
    
    if request.method == 'POST':
        new_title = request.POST.get('task')
        if new_title and new_title.strip():
            task.title = new_title
            task.save()
            print(f"Task updated: {new_title}")
            return redirect('todo')
    
    context = {'task': task}
    return render(request, 'edit_task.html', context)


def delete_task(request, task_id):
    """Delete a task"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    try:
        task = models.Todo.objects.get(srno=task_id, user=request.user)
        task.delete()
        print(f"Task deleted: {task.title}")
    except models.Todo.DoesNotExist:
        pass
    
    return redirect('todo')


def logout(request):
    """Logout the current user"""
    auth_logout(request)
    print(f"User logged out")
    return redirect('login')