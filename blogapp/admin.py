from django.contrib import admin
from django.contrib import admin
from .models import UserProfile, BlogPost, Comment

# Register your models here.


# For better display in admin panel (optional)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'contact_number')
    search_fields = ('user__username', 'contact_number')

class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at')
    search_fields = ('title', 'author__username')
    list_filter = ('created_at',)

class CommentAdmin(admin.ModelAdmin):
    list_display = ('blog', 'author', 'created_at')
    search_fields = ('blog__title', 'author__username')
    list_filter = ('created_at',)

# Registering the models
admin.site.register(UserProfile, UserProfileAdmin)
# admin.site.register(Post, BlogPostAdmin)
admin.site.register(Comment, CommentAdmin)
