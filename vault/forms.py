from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Category, Section, SubCategory, ContentItem

class SignUpForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        label="Email Address",
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'class': 'form-input', 'id': 'id_signup_email'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'At least 6 characters', 'class': 'form-input', 'id': 'id_signup_password'}),
        min_length=6,
        label="Password"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat your password', 'class': 'form-input', 'id': 'id_signup_confirm_password'}),
        label="Confirm Password"
    )

    class Meta:
        model = User
        fields = ['email', 'password']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            return email
        email = email.lower().strip()
        if User.objects.filter(username__iexact=email).exists() or User.objects.filter(email__iexact=email).exists():
            raise ValidationError("A user with this email address already exists. Please sign in instead.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match. Please verify both passwords.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'icon', 'color']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Category Name (e.g. Programming, Work, College)', 'class': 'form-input'}),
            'icon': forms.TextInput(attrs={'placeholder': 'Icon (e.g. fa-folder, fa-bookmark, fa-code)', 'class': 'form-input'}),
            'color': forms.TextInput(attrs={'type': 'color', 'class': 'form-color-picker'}),
        }


class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Section Title (e.g. WhatsApp Python Group, ML Course)', 'class': 'form-input'}),
            'description': forms.Textarea(attrs={'placeholder': 'Description of this section or study group...', 'rows': 3, 'class': 'form-input'}),
        }


class SubCategoryForm(forms.ModelForm):
    class Meta:
        model = SubCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Sub-category Name (e.g. Module 1, Cheat Sheets)', 'class': 'form-input'}),
        }


class ContentItemForm(forms.ModelForm):
    new_sub_category_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': '+ Or type a new sub-category name to create...', 'class': 'form-input'})
    )

    class Meta:
        model = ContentItem
        fields = ['title', 'text_content', 'description', 'sub_category', 'item_type', 'link_url', 'file', 'tags', 'priority']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Enter a descriptive title', 'class': 'form-input'}),
            'text_content': forms.Textarea(attrs={'placeholder': 'Write or paste text note content...', 'rows': 6, 'class': 'form-input form-textarea'}),
            'description': forms.Textarea(attrs={'placeholder': 'Optional brief notes or comments...', 'rows': 2, 'class': 'form-input'}),
            'sub_category': forms.Select(attrs={'class': 'form-input'}),
            'item_type': forms.Select(attrs={'class': 'form-input', 'id': 'id_item_type'}),
            'link_url': forms.URLInput(attrs={'placeholder': 'https://example.com or video/image link', 'class': 'form-input', 'id': 'id_link_url'}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-input-file', 'id': 'id_file'}),
            'tags': forms.TextInput(attrs={'placeholder': 'e.g. #Exam, #Python, #Urgent', 'class': 'form-input'}),
            'priority': forms.Select(attrs={'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        section = kwargs.pop('section', None)
        super().__init__(*args, **kwargs)
        if section:
            self.fields['sub_category'].queryset = SubCategory.objects.filter(section=section)
        else:
            self.fields['sub_category'].queryset = SubCategory.objects.none()
        
        self.fields['sub_category'].required = False
        self.fields['sub_category'].empty_label = "-- Select Existing Sub-category --"

    def clean(self):
        cleaned_data = super().clean()
        sub_category = cleaned_data.get('sub_category')
        new_sub_name = cleaned_data.get('new_sub_category_name', '').strip()
        
        if not sub_category and not new_sub_name:
            self.add_error('sub_category', 'Selecting or entering a Sub-category is mandatory for saving items!')

        item_type = cleaned_data.get('item_type')
        link_url = cleaned_data.get('link_url')
        file = cleaned_data.get('file')
        text_content = cleaned_data.get('text_content')
        title = cleaned_data.get('title')

        if item_type == 'LINK':
            if not link_url:
                self.add_error('link_url', 'A URL is required for Bookmarks.')
        elif item_type == 'NOTE':
            if not text_content and not title:
                self.add_error('text_content', 'Note content or title is required.')
        elif item_type == 'IMAGE':
            if not file and not link_url:
                self.add_error('file', 'An uploaded image file or image URL is required for Images.')
        elif item_type in ['VIDEO', 'AUDIO', 'FILE']:
            if not file and not link_url:
                self.add_error('file', f'A file or link URL is required for {item_type.lower()} items.')
        elif item_type == 'ALL':
            if not link_url and not text_content and not file and not title:
                self.add_error('title', 'Please provide a title or content for this item.')

        return cleaned_data
