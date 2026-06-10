from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('browse/', views.BrowsePetsView.as_view(), name='browse'),
    path('pet/<int:pk>/', views.PetDetailView.as_view(), name='pet_detail'),
    path('pet/new/', views.PetCreateView.as_view(), name='pet_create'),
    path('pet/<int:pk>/edit/', views.PetUpdateView.as_view(), name='pet_edit'),
    path('pet/<int:pk>/report/', views.ReportListingView.as_view(), name='report_listing'),
    
    # Dashboard & Inquiries
    path('dashboard/', views.OwnerDashboardView.as_view(), name='owner_dashboard'),
    path('inquiry/<int:pk>/<str:action>/', views.InquiryStatusUpdateView.as_view(), name='inquiry_status_update'),
    
    # Profile & Verification
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/verify/', views.VerifyOwnerView.as_view(), name='verify_owner'),
    
    # Authentication
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
]
