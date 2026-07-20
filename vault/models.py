import uuid
import os
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

def validate_file_size(value):
    limit = 500 * 1024 * 1024  # 500 MB
    if value.size > limit:
        raise ValidationError('File size cannot exceed 500 MB.')

class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    icon = models.CharField(max_length=50, default='fa-folder')
    color = models.CharField(max_length=20, default='#e05d38')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('name', 'user')
        verbose_name_plural = 'categories'

    def __str__(self):
        return f"{self.name} ({self.user.email})"

class Section(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sections')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='sections')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-updated_at', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.user.email})"

    @property
    def total_items_count(self):
        return self.items.count()

class SubCategory(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='subcategories')
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'sub categories'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} in {self.section.title}"

class ContentItem(models.Model):
    ITEM_TYPES = [
        ('ALL', 'All Resource Types (Link + Note + File)'),
        ('LINK', 'Link / Bookmark'),
        ('NOTE', 'Text Note / Pad'),
        ('IMAGE', 'Image / Photo'),
        ('VIDEO', 'Video'),
        ('AUDIO', 'Audio'),
        ('FILE', 'Document / File'),
    ]

    PRIORITY_CHOICES = [
        ('NORMAL', 'Normal'),
        ('HIGH', 'High Priority'),
        ('URGENT', 'Urgent / Exam'),
        ('REVISION', 'Revision Needed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contents')
    section = models.ForeignKey(Section, on_delete=models.CASCADE, null=True, blank=True, related_name='items')
    sub_category = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='items')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='items')
    
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    text_content = models.TextField(blank=True, null=True)
    item_type = models.CharField(max_length=10, choices=ITEM_TYPES)
    
    # URL for LINK, VIDEO, or IMAGE url
    link_url = models.URLField(max_length=1000, blank=True, null=True)
    favicon_url = models.URLField(max_length=1000, blank=True, null=True)
    
    # File for IMAGE, VIDEO, AUDIO, FILE types
    file = models.FileField(upload_to='uploads/%Y/%m/%d/', blank=True, null=True, validators=[validate_file_size])
    
    # Tags & Priority
    tags = models.CharField(max_length=255, blank=True, null=True)
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='NORMAL')
    
    is_pinned = models.BooleanField(default=False)
    
    # Sharing functionality
    share_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_shared = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-updated_at', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_item_type_display()}) - {self.user.email}"

    def delete(self, *args, **kwargs):
        if self.file:
            if os.path.exists(self.file.path):
                try:
                    os.remove(self.file.path)
                except OSError:
                    pass
        super().delete(*args, **kwargs)

    @property
    def filename(self):
        if self.file:
            return os.path.basename(self.file.name)
        return ""

    @property
    def tag_list(self):
        if self.tags:
            return [t.strip() for t in self.tags.split(',') if t.strip()]
        return []
