from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Q, Value  # Добавь Value сюда
from django.db.models.functions import Coalesce  # Добавь эту строку

from .models import Post, Vote
from .forms import PostForm


# 1. ЛОГИН
def login_view(request):
    if request.user.is_authenticated:
        return redirect('post_list')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('post_list')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# 2. РЕГИСТРАЦИЯ
def register_view(request):
    if request.user.is_authenticated:
        return redirect('post_list')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('post_list')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})


# 3. ВЫХОД
def logout_view(request):
    logout(request)
    return redirect('login_view')


# 4. СПИСОК ПОСТОВ (Топ за 24 часа)
@login_required(login_url='login_view')
def post_list(request):
    time_threshold = timezone.now() - timedelta(hours=24)

    posts = Post.objects.annotate(
        # Coalesce говорит: если сумма NULL, запиши 0
        recent_score=Coalesce(
            Sum('votes__value', filter=Q(votes__created_at__gte=time_threshold)),
            Value(0)
        )
    ).order_by('-recent_score', '-created_at')

    return render(request, 'posts.html', {'posts': posts})


# 5. МОИ ПОСТЫ
@login_required(login_url='login_view')
def my_posts(request):
    posts = Post.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_posts.html', {'posts': posts})


# 6. СОЗДАНИЕ ПОСТА
@login_required(login_url='login_view')
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('post_list')
    else:
        form = PostForm()
    return render(request, 'post_form.html', {'form': form, 'title': 'Новый пост'})


# 7. РЕДАКТИРОВАНИЕ
@login_required(login_url='login_view')
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk, user=request.user)
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('my_posts')
    else:
        form = PostForm(instance=post)
    return render(request, 'post_form.html', {'form': form, 'title': 'Редактировать пост'})


# 8. УДАЛЕНИЕ
@login_required(login_url='login_view')
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, user=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('my_posts')
    return render(request, 'post_confirm_delete.html', {'post': post})


# 9. ГОЛОСОВАНИЕ
@login_required(login_url='login_view')
def vote_post(request, pk, vote_type):
    post = get_object_or_404(Post, pk=pk)
    value = 1 if vote_type == 'up' else -1

    vote, created = Vote.objects.get_or_create(
        user=request.user,
        post=post,
        defaults={'value': value}
    )

    if not created:
        if vote.value == value:
            vote.delete()  # Отмена голоса при повторном клике
        else:
            vote.value = value  # Изменение выбора
            vote.save()

    return redirect('post_list')