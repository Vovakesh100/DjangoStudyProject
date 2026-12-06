from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', LoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('users/<str:username>/', views.profile, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('posts/new/', views.post_create, name='post_create'),
    path('posts/<int:pk>/', views.post_detail, name='post_detail'),
    path('posts/<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('posts/<int:pk>/delete/', views.post_delete, name='post_delete'),
    path('posts/<int:pk>/like/', views.post_like, name='post_like'),
    path('posts/<int:pk>/unlike/', views.post_unlike, name='post_unlike'),
    path('posts/<int:pk>/comments/', views.comment_create, name='comment_create'),
    path('comments/<int:pk>/delete/', views.comment_delete, name='comment_delete'),
    path('people/', views.people, name='people'),
    path('friends/<str:username>/request/', views.friend_request, name='friend_request'),
    path('friends/<str:username>/accept/', views.friend_accept, name='friend_accept'),
    path('friends/<str:username>/decline/', views.friend_decline, name='friend_decline'),
    path('friends/<str:username>/remove/', views.friend_remove, name='friend_remove'),
]
