import re
import os
import urllib.parse
import zipfile
from django.core.files.base import ContentFile
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponseForbidden, Http404, HttpResponse, JsonResponse
from django.db.models import Q, Count

from .models import Category, Section, SubCategory, ContentItem
from .forms import SignUpForm, CategoryForm, SectionForm, SubCategoryForm, ContentItemForm

def get_favicon(url):
    if not url:
        return None
    try:
        parsed = urllib.parse.urlparse(url)
        domain = parsed.netloc or parsed.path.split('/')[0]
        if domain:
            return f"https://www.google.com/s2/favicons?domain={domain}&sz=64"
    except Exception:
        pass
    return None

def analyze_and_enrich_item(url, context_text=""):
    parsed = urllib.parse.urlparse(url) if url else None
    domain = (parsed.netloc or '').lower() if parsed else ''
    path = (parsed.path or '').strip('/') if parsed else ''
    query = (parsed.query or '').lower() if parsed else ''

    url_combo = f"{domain} {path} {query}".lower()

    # Rule 2: URL-ONLY Platform & Domain Sub-Category Classifier
    sub_category_name = None

    if 'github.com' in domain or 'gitlab.com' in domain:
        sub_category_name = 'GitHub'
    elif 'youtube.com' in domain or 'youtu.be' in domain:
        sub_category_name = 'YouTube'
    elif 'linkedin.com' in domain:
        sub_category_name = 'LinkedIn'
    elif 'medium.com' in domain:
        sub_category_name = 'Medium'
    elif 'leetcode.com' in domain or 'hackerrank.com' in domain:
        sub_category_name = 'LeetCode & Coding'
    elif any(k in url_combo for k in ['huggingface.co', 'openai.com', 'kaggle.com', 'replicate.com', 'claude.ai', 'gemini.google']):
        sub_category_name = '🤖 AI & Machine Learning'
    elif any(k in url_combo for k in ['zomato.com', 'swiggy.com', 'ubereats.com', 'food.com', 'allrecipes.com']):
        sub_category_name = '🍔 Food & Dining'
    elif any(k in url_combo for k in ['tripadvisor.com', 'booking.com', 'airbnb.com', 'expedia.com', 'make-my-trip']):
        sub_category_name = '✈️ Travel & Places'
    elif any(k in url_combo for k in ['instagram.com', 'facebook.com', 'twitter.com', 'x.com', 'reddit.com']):
        sub_category_name = '🌐 Social Media'
    elif any(k in url_combo for k in ['spotify.com', 'soundcloud.com', 'music.apple.com']):
        sub_category_name = '🎵 Music & Audio'

    if not sub_category_name:
        clean_domain = domain.replace('www.', '').capitalize()
        sub_category_name = clean_domain if (clean_domain and len(clean_domain) > 2) else 'Others'

    # Rule 3: Title derived strictly from URL path slugs or Domain
    smart_title = ""
    if path:
        ignore_words = {'watch', 'view', 'p', 'status', 'posts', 'repo', 'models', 'jobs', 'item'}
        path_slugs = [
            slug.replace('-', ' ').replace('_', ' ').title()
            for slug in path.split('/')
            if slug and len(slug) > 1 and not slug.isdigit() and slug.lower() not in ignore_words
        ]
        if path_slugs:
            smart_title = " - ".join(path_slugs[-2:])

    if not smart_title or len(smart_title) < 3:
        clean_domain = domain.replace('www.', '').capitalize()
        smart_title = f"{clean_domain or 'Web'} Link"

    description = f"Resource imported under '{sub_category_name}' from {domain or 'URL import'}."

    return {
        'sub_category_name': sub_category_name,
        'smart_title': smart_title[:100],
        'description': description,
    }

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    login_form = AuthenticationForm()
    signup_form = SignUpForm()
    return render(request, 'vault/landing.html', {
        'login_form': login_form,
        'signup_form': signup_form,
    })

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to your LinkVault workspace!")
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
            referer = request.META.get('HTTP_REFERER', '')
            if 'signup' not in referer and ('landing' in referer or referer.endswith('/')):
                login_form = AuthenticationForm()
                return render(request, 'vault/landing.html', {
                    'login_form': login_form,
                    'signup_form': form,
                    'open_signup_modal': True
                })
    else:
        form = SignUpForm()
    return render(request, 'vault/signup.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.email}!")
                return redirect('dashboard')
        else:
            messages.error(request, "Invalid email or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'vault/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('landing')

@login_required
def dashboard_view(request):
    user = request.user
    
    if request.method == 'POST' and 'create_category' in request.POST:
        cat_form = CategoryForm(request.POST)
        if cat_form.is_valid():
            cat_name = cat_form.cleaned_data['name'].strip()
            if Category.objects.filter(user=user, name__iexact=cat_name).exists():
                messages.warning(request, f"Category '{cat_name}' already exists.")
            else:
                cat = cat_form.save(commit=False)
                cat.user = user
                cat.save()
                messages.success(request, f"Category '{cat.name}' created!")
        return redirect('dashboard')

    categories = user.categories.all()
    for cat in categories:
        cat.total_stored_items = user.contents.filter(Q(category=cat) | Q(section__category=cat)).count()
        cat.section_count = cat.sections.count()

    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()
    
    selected_category = None
    sections = user.sections.annotate(item_count=Count('items'))
    
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id, user=user)
        sections = sections.filter(category=selected_category)
        
    if search_query:
        sections = sections.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    all_user_items = user.contents.all()
    stats = {
        'total_sections': user.sections.count(),
        'total_items': all_user_items.count(),
        'links': all_user_items.filter(item_type='LINK').count(),
        'notes': all_user_items.filter(item_type='NOTE').count(),
        'media': all_user_items.filter(item_type__in=['IMAGE', 'VIDEO', 'AUDIO', 'FILE']).count(),
    }

    section_form = SectionForm()
    cat_form = CategoryForm()

    context = {
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
        'sections': sections,
        'stats': stats,
        'section_form': section_form,
        'cat_form': cat_form,
    }
    return render(request, 'vault/dashboard.html', context)

@login_required
def add_section_view(request):
    if request.method == 'POST':
        form = SectionForm(request.POST)
        if form.is_valid():
            section = form.save(commit=False)
            section.user = request.user
            section.save()
            messages.success(request, f"Section '{section.title}' created! Now add your links, notes, and study media.")
            return redirect('section_detail', section_id=section.id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")
    return redirect('dashboard')

@login_required
def section_detail_view(request, section_id):
    user = request.user
    section = get_object_or_404(Section, id=section_id, user=user)
    
    sub_category_id = request.GET.get('sub')
    type_filter = request.GET.get('type')
    tag_filter = request.GET.get('tag')
    priority_filter = request.GET.get('priority')
    search_query = request.GET.get('q', '').strip()
    
    items = section.items.all()
    
    selected_sub_category = None
    if sub_category_id:
        selected_sub_category = get_object_or_404(SubCategory, id=sub_category_id, section=section)
        items = items.filter(sub_category=selected_sub_category)
        
    if type_filter and type_filter in ['ALL', 'LINK', 'NOTE', 'IMAGE', 'VIDEO', 'AUDIO', 'FILE']:
        items = items.filter(item_type=type_filter)
        
    if tag_filter:
        items = items.filter(tags__icontains=tag_filter)
        
    if priority_filter and priority_filter in ['HIGH', 'URGENT', 'REVISION']:
        items = items.filter(priority=priority_filter)
        
    if search_query:
        items = items.filter(
            Q(title__icontains=search_query) |
            Q(text_content__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(link_url__icontains=search_query) |
            Q(tags__icontains=search_query)
        )

    for item in items:
        item.absolute_share_url = request.build_absolute_uri(
            reverse('shared_item', args=[item.share_token])
        )

    sub_categories = section.subcategories.annotate(item_count=Count('items'))
    item_form = ContentItemForm(section=section)
    sub_cat_form = SubCategoryForm()

    context = {
        'section': section,
        'items': items,
        'sub_categories': sub_categories,
        'selected_sub_category': selected_sub_category,
        'type_filter': type_filter,
        'tag_filter': tag_filter,
        'priority_filter': priority_filter,
        'search_query': search_query,
        'item_form': item_form,
        'sub_cat_form': sub_cat_form,
    }
    return render(request, 'vault/section_detail.html', context)



@login_required
def export_section_view(request, section_id):
    section = get_object_or_404(Section, id=section_id, user=request.user)
    fmt = request.GET.get('format')
    items = section.items.all()

    if fmt == 'md':
        md_text = f"# {section.title}\n"
        if section.description:
            md_text += f"*{section.description}*\n\n"
        for sub in section.subcategories.all():
            md_text += f"\n## {sub.name}\n"
            for item in sub.items.all():
                md_text += f"- **{item.title}** ({item.get_item_type_display()})\n"
                if item.link_url:
                    md_text += f"  Link: {item.link_url}\n"
                if item.text_content:
                    md_text += f"  Note: {item.text_content}\n"
        response = HttpResponse(md_text, content_type='text/markdown')
        response['Content-Disposition'] = f'attachment; filename="{section.title.replace(" ", "_")}_Export.md"'
        return response

    return render(request, 'vault/export_section.html', {
        'section': section,
        'items': items,
    })

@login_required
def edit_section_view(request, section_id):
    section = get_object_or_404(Section, id=section_id, user=request.user)
    if request.method == 'POST':
        form = SectionForm(request.POST, instance=section)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated section '{section.title}'.")
            return redirect('section_detail', section_id=section.id)
    return redirect('dashboard')

@login_required
def delete_section_view(request, section_id):
    section = get_object_or_404(Section, id=section_id, user=request.user)
    title = section.title
    section.delete()
    messages.success(request, f"Deleted section '{title}'.")
    return redirect('dashboard')

@login_required
def add_sub_category_view(request, section_id):
    section = get_object_or_404(Section, id=section_id, user=request.user)
    if request.method == 'POST':
        form = SubCategoryForm(request.POST)
        if form.is_valid():
            sub_cat = form.save(commit=False)
            sub_cat.section = section
            sub_cat.save()
            messages.success(request, f"Sub-category '{sub_cat.name}' added to {section.title}.")
    return redirect('section_detail', section_id=section.id)

@login_required
def add_content_view(request):
    if request.method == 'POST':
        section_id = request.POST.get('section_id')
        section = None
        if section_id:
            section = get_object_or_404(Section, id=section_id, user=request.user)
            
        form = ContentItemForm(request.POST, request.FILES, section=section)
        if form.is_valid():
            content_item = form.save(commit=False)
            content_item.user = request.user
            content_item.section = section
            if section:
                content_item.category = section.category

            new_sub_name = form.cleaned_data.get('new_sub_category_name', '').strip()
            if new_sub_name and section:
                sub_obj, _ = SubCategory.objects.get_or_create(section=section, name=new_sub_name)
                content_item.sub_category = sub_obj

            if content_item.link_url:
                content_item.favicon_url = get_favicon(content_item.link_url)

            content_item.save()
            messages.success(request, f"Added '{content_item.title or content_item.get_item_type_display()}'!")
            
            if section:
                return redirect('section_detail', section_id=section.id)
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.replace('_', ' ').capitalize()}: {error}")
            if section:
                return redirect('section_detail', section_id=section.id)
    return redirect('dashboard')

@login_required
def edit_content_view(request, item_id):
    item = get_object_or_404(ContentItem, id=item_id, user=request.user)
    if request.method == 'POST':
        form = ContentItemForm(request.POST, request.FILES, instance=item, section=item.section)
        if form.is_valid():
            content_item = form.save(commit=False)
            if content_item.link_url:
                content_item.favicon_url = get_favicon(content_item.link_url)
            content_item.save()
            messages.success(request, f"Updated '{item.title}' successfully!")
            if item.section:
                return redirect('section_detail', section_id=item.section.id)
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Edit Error - {field.capitalize()}: {error}")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@login_required
def update_category_view(request, category_id):
    category = get_object_or_404(Category, id=category_id, user=request.user)
    if request.method == 'POST':
        cat_form = CategoryForm(request.POST, instance=category)
        if cat_form.is_valid():
            cat_form.save()
            messages.success(request, f"Updated category '{category.name}'.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@login_required
def toggle_pin_view(request, item_id):
    item = get_object_or_404(ContentItem, id=item_id, user=request.user)
    item.is_pinned = not item.is_pinned
    item.save()
    status_str = "Pinned" if item.is_pinned else "Unpinned"
    messages.success(request, f"{status_str} '{item.title}'.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@login_required
def delete_content_view(request, item_id):
    item = get_object_or_404(ContentItem, id=item_id, user=request.user)
    title = item.title or "Item"
    item.delete()
    messages.success(request, f"Deleted '{title}'.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

@login_required
def delete_category_view(request, category_id):
    category = get_object_or_404(Category, id=category_id, user=request.user)
    name = category.name
    category.delete()
    messages.success(request, f"Deleted category '{name}'.")
    return redirect('dashboard')

@login_required
def toggle_share_view(request, item_id):
    item = get_object_or_404(ContentItem, id=item_id, user=request.user)
    item.is_shared = not item.is_shared
    item.save()
    
    if item.is_shared:
        share_url = request.build_absolute_uri(reverse('shared_item', args=[item.share_token]))
        messages.success(request, f"Public link generated: {share_url}")
    else:
        messages.info(request, f"Disabled sharing for '{item.title}'.")
        
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

def shared_item_view(request, share_token):
    try:
        item = ContentItem.objects.get(share_token=share_token)
    except (ContentItem.DoesNotExist, ValidationError):
        raise Http404("Shared content not found.")

    if not item.is_shared:
        raise Http404("This item is private and is no longer being shared.")
        
    return render(request, 'vault/shared.html', {'item': item})
