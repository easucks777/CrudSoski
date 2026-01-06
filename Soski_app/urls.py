from django.urls import path
from . import views

urlpatterns = [
    # Авторизация
    path('', views.login_view, name='login_view'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Посты
    path('posts/', views.post_list, name='post_list'),
    path('posts/create/', views.post_create, name='post_create'),
    path('my-posts/', views.my_posts, name='my_posts'),

    # Редактирование и удаление (с использованием первичного ключа PK)
    path('posts/<int:pk>/edit/', views.post_update, name='post_update'),
    path('posts/<int:pk>/delete/', views.post_delete, name='post_delete'),

    path('posts/<int:pk>/vote/<str:vote_type>/', views.vote_post, name='vote_post'),
]