from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.models import User
from .models import UserProfile, BlogPost, Comment
from .forms import UserForm, UserProfileForm, UserUpdateForm, BlogPostForm
from django.contrib.auth.models import User
from django.core.mail import send_mail
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils.crypto import get_random_string
from .models import UserProfile
from django.conf import settings



# -------------------- AUTH --------------------
def register_view(request):
    if request.method == 'POST':
        user_form = UserForm(request.POST)
        profile_form = UserProfileForm(request.POST, request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')

            if password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return redirect('register')

            user.set_password(password)
            user.save()

            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()

            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        user_form = UserForm()
        profile_form = UserProfileForm()

    return render(request, 'register.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')
            return redirect('login')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# -------------------- PROFILE --------------------
@login_required
def profile_view(request):
    try:
        user_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        user_profile = None

    return render(request, 'profile.html', {
        'user_profile': user_profile,
        'user': request.user
    })


@login_required
def edit_profile(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=user_profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=user_profile)

    return render(request, 'edit.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


# -------------------- HOME --------------------
@login_required
def home_view(request):
    try:
        user_profile = request.user.userprofile
    except ObjectDoesNotExist:
        user_profile = None

    # Fetch latest blogs to show on homepage
    blogs = BlogPost.objects.all().order_by('-created_at')[:6]  # show latest 6 posts

    return render(request, 'home.html', {
        'user_profile': user_profile,
        'blogs': blogs
    })


# -------------------- BLOG --------------------
@login_required
def blog_list(request):
    query = request.GET.get('q')
    if query:
        blogs = BlogPost.objects.filter(title__icontains=query)
    else:
        blogs = BlogPost.objects.all().order_by('-created_at')

    paginator = Paginator(blogs, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'blog_list.html', {'page_obj': page_obj, 'query': query})


@login_required
def create_post(request):
    if request.method == 'POST':
        form = BlogPostForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user  # ✅ set logged-in user as the author
            blog.save()
            return redirect('home')  # redirect to home after saving
    else:
        form = BlogPostForm()

    return render(request, 'create_post.html', {'form': form})

@login_required
def edit_blog(request, blog_id):
    blog = get_object_or_404(BlogPost, id=blog_id, author=request.user)
    if request.method == 'POST':
        form = BlogPostForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            form.save()
            messages.success(request, "Blog updated successfully!")
            return redirect('blog_list')
    else:
        form = BlogPostForm(instance=blog)

    return render(request, 'edit_blog.html', {'form': form})


@login_required
def delete_blog(request, blog_id):
    blog = get_object_or_404(BlogPost, id=blog_id, author=request.user)
    if request.method == 'POST':
        blog.delete()
        messages.success(request, "Blog deleted successfully!")
        return redirect('blog_list')

    return render(request, 'delete_blog.html', {'blog': blog})


# -------------------- COMMENTS --------------------
@login_required
def add_comment(request, blog_id):
    blog = get_object_or_404(BlogPost, id=blog_id)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()  # Get text safely, strip spaces

        # ✅ Only save if text is not empty
        if text:
            Comment.objects.create(blog=blog, author=request.user, text=text)
        else:
            messages.warning(request, "Comment cannot be empty.")  # Optional
    return redirect('view_blog', blog_id=blog.id)



@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, author=request.user)

    if request.method == 'POST':
        new_text = request.POST.get('text', '').strip()
        if new_text:
            comment.text = new_text
            comment.save()
            return redirect('view_blog', blog_id=comment.blog.id)
        else:
            messages.warning(request, "Comment cannot be empty.")

    return render(request, 'edit_comment.html', {'comment': comment})

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, author=request.user)
    blog_id = comment.blog.id
    comment.delete()
    return redirect('view_blog', blog_id=blog_id)


def view_blog(request, blog_id):
    blog = get_object_or_404(BlogPost, id=blog_id)
    comments = Comment.objects.filter(blog=blog).order_by('-created_at')
    return render(request, 'view_blog.html', {
        'blog': blog,
        'comments': comments
    })


@api_view(['POST'])
def forgot_password(request):
    email = request.data.get('email')

    try:
        user = User.objects.get(email=email)
        token = get_random_string(length=32)

        # Save token in user profile
        profile, created = UserProfile.objects.get_or_create(user=user)
        profile.reset_token = token
        profile.save()

        # Create password reset link
        reset_link = f"http://127.0.0.1:8000/reset-password/{token}/"

        # Send reset email
        send_mail(
            subject='Password Reset Request',
            message=f'Hi {user.username},\n\nClick the link below to reset your password:\n{reset_link}',
            from_email='noreply@yourapp.com',
            recipient_list=[email],
            fail_silently=False,
        )

        return Response({'message': 'Password reset link has been sent to your email.'}, status=status.HTTP_200_OK)

    except User.DoesNotExist:
        return Response({'error': 'No user found with this email.'}, status=status.HTTP_404_NOT_FOUND)
    

@api_view(['POST'])
def reset_password(request, token):
    new_password = request.data.get('new_password')

    try:
        profile = UserProfile.objects.get(reset_token=token)
        user = profile.user
        user.set_password(new_password)
        user.save()

        # Clear token after successful reset
        profile.reset_token = None
        profile.save()

        return Response({'message': 'Password reset successful. You can now log in.'}, status=status.HTTP_200_OK)

    except UserProfile.DoesNotExist:
        return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_400_BAD_REQUEST)



# store tokens in a dict for simplicity (in production, use a model)
reset_tokens = {}

def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            token = get_random_string(20)
            reset_tokens[token] = user.username
            reset_link = f"http://127.0.0.1:8000/reset-password/{token}/"

            # Send the reset link to user's email
            subject = "Password Reset Request"
            message = f"Hi {user.username},\n\nClick the link below to reset your password:\n{reset_link}\n\nIf you didn't request this, you can ignore this email."
            from_email = settings.DEFAULT_FROM_EMAIL
            recipient_list = [email]

            send_mail(subject, message, from_email, recipient_list)

            messages.success(request, f"A password reset link has been sent to {email}.")
            return redirect('forgot_password')

        except User.DoesNotExist:
            messages.error(request, "No user found with that email.")
            return redirect('forgot_password')

    return render(request, 'forgot_password.html')


def reset_password_view(request, token):
    username = reset_tokens.get(token)
    if not username:
        messages.error(request, "Invalid or expired token.")
        return redirect('forgot_password')

    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('reset_password', token=token)

        user = User.objects.get(username=username)
        user.set_password(password)
        user.save()
        messages.success(request, "Password reset successful! You can now log in.")
        del reset_tokens[token]
        return redirect('login')

    return render(request, 'reset_password.html', {'token': token})