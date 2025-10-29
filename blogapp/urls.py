from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.login_view, name='login'),
    path('home/', views.home_view, name='home'),  # Root URL
        
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # Blog views
    path('blogs/', views.blog_list, name='blog_list'),
    path('create/', views.create_post, name='create_post'),
    path('edit/<int:blog_id>/', views.edit_blog, name='edit_blog'),
    path('delete/<int:blog_id>/', views.delete_blog, name='delete_blog'),

    # Comment views
    # path('comment/add/<int:blog_id>/', views.add_comment, name='add_comment'),




#     path('reset_password/',
#          auth_views.PasswordResetView.as_view(template_name='reset_password/reset_password.html'),
#          name='reset_password'),

#     path('reset_password_sent/',
#          auth_views.PasswordResetDoneView.as_view(template_name='reset_password/reset_password_sent.html'),
#          name='password_reset_done'),

#     path('reset/<uidb64>/<token>/',
#          auth_views.PasswordResetConfirmView.as_view(template_name='reset_password/reset_password_confirm.html'),
#          name='password_reset_confirm'),

#     path('reset_password_complete/',
#          auth_views.PasswordResetCompleteView.as_view(template_name='reset_password/reset_password_complete.html'),
#          name='password_reset_complete'),

    path('profile/', views.profile_view, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),


    path('view/<int:blog_id>/', views.view_blog, name='view_blog'),
    path('edit/<int:blog_id>/', views.edit_blog, name='edit_blog'),
    path('delete/<int:blog_id>/', views.delete_blog, name='delete_blog'),

    path('add_comment/<int:blog_id>/', views.add_comment, name='add_comment'),  
    path('comment/edit/<int:comment_id>/', views.edit_comment, name='edit_comment'),
    path('comment/delete/<int:comment_id>/', views.delete_comment, name='delete_comment'),

#     path('forgot-password/', views.forgot_password, name='forgot_password'),
#     path('reset-password/<str:token>/', views.reset_password, name='reset_password'),

    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-password/<str:token>/', views.reset_password_view, name='reset_password'),




]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)