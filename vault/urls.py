from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Section Endpoints
    path('section/add/', views.add_section_view, name='add_section'),
    path('section/<int:section_id>/', views.section_detail_view, name='section_detail'),
    path('section/edit/<int:section_id>/', views.edit_section_view, name='edit_section'),
    path('section/delete/<int:section_id>/', views.delete_section_view, name='delete_section'),
    path('section/<int:section_id>/sub-category/add/', views.add_sub_category_view, name='add_sub_category'),
    
    
    # 1-Click Printable PDF & Markdown Export
    path('section/<int:section_id>/export/', views.export_section_view, name='export_section'),
    
    # Item Endpoints
    path('add/', views.add_content_view, name='add_content'),
    path('edit/<int:item_id>/', views.edit_content_view, name='edit_content'),
    path('pin/<int:item_id>/', views.toggle_pin_view, name='toggle_pin'),
    path('delete/<int:item_id>/', views.delete_content_view, name='delete_content'),
    
    # Category Endpoints
    path('update-category/<int:category_id>/', views.update_category_view, name='update_category'),
    path('delete-category/<int:category_id>/', views.delete_category_view, name='delete_category'),
    
    # Sharing Endpoints
    path('share/toggle/<int:item_id>/', views.toggle_share_view, name='toggle_share'),
    path('shared/<uuid:share_token>/', views.shared_item_view, name='shared_item'),
]
