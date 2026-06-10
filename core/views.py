from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import login, logout
from django.contrib import messages
from django.db.models import Q, Count
from django.urls import reverse_lazy, reverse

from django.contrib.auth.models import User
from .models import Profile, PetListing, PetImage, Inquiry, Report
from .forms import (
    UserRegisterForm, UserUpdateForm, ProfileUpdateForm,
    PetListingForm, PetImageFormSet, InquiryForm, ReportForm
)

class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Statistics
        context['pets_available'] = PetListing.objects.filter(status='Available').count()
        context['successful_adoptions'] = PetListing.objects.filter(status='Adopted').count()
        context['active_users'] = User.objects.count()
        
        # Featured pets (newest available listings)
        context['featured_pets'] = PetListing.objects.filter(status='Available')[:6]
        return context


class BrowsePetsView(ListView):
    model = PetListing
    template_name = 'browse.html'
    context_object_name = 'pets'
    paginate_by = 9

    def get_queryset(self):
        queryset = PetListing.objects.all()
        
        # Search query (name or breed)
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) | 
                Q(breed__icontains=q) | 
                Q(location__icontains=q)
            )

        # Filters
        pet_type = self.request.GET.get('pet_type')
        if pet_type and pet_type != 'All':
            queryset = queryset.filter(pet_type=pet_type)
            
        gender = self.request.GET.get('gender')
        if gender and gender != 'All':
            queryset = queryset.filter(gender=gender)
            
        location = self.request.GET.get('location')
        if location:
            queryset = queryset.filter(location__icontains=location)
            
        vaccinated = self.request.GET.get('vaccinated')
        if vaccinated == 'on':
            queryset = queryset.filter(vaccination_status='Fully Vaccinated')
            
        good_with_children = self.request.GET.get('good_with_children')
        if good_with_children == 'on':
            queryset = queryset.filter(good_with_children=True)
            
        good_with_pets = self.request.GET.get('good_with_pets')
        if good_with_pets == 'on':
            queryset = queryset.filter(good_with_pets=True)

        # Sorting
        sort_by = self.request.GET.get('sort_by', 'newest')
        if sort_by == 'newest':
            queryset = queryset.order_by('-created_at')
        elif sort_by == 'oldest':
            queryset = queryset.order_by('created_at')
        elif sort_by == 'weight':
            queryset = queryset.order_by('weight_kg')
        elif sort_by == 'recently_updated':
            queryset = queryset.order_by('-updated_at')
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pet_types'] = ['Dog', 'Cat', 'Bird', 'Rabbit', 'Others']
        context['genders'] = ['Male', 'Female', 'Unknown']
        
        # Preserve search/filter query params in pagination links
        query_params = self.request.GET.copy()
        if 'page' in query_params:
            del query_params['page']
        context['query_string'] = query_params.urlencode()
        return context


class PetDetailView(DetailView):
    model = PetListing
    template_name = 'pet_detail.html'
    context_object_name = 'pet'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['inquiry_form'] = InquiryForm()
        context['report_form'] = ReportForm()
        # Secondary gallery images
        context['gallery_images'] = self.object.images.all()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        
        # Don't allow owner to make inquiry or inquiries on adopted pets
        if self.object.owner == request.user:
            messages.error(request, "You cannot send an inquiry for your own pet.")
            return redirect('pet_detail', pk=self.object.pk)
        
        if self.object.status == 'Adopted':
            messages.error(request, "This pet has already been adopted. Inquiries are closed.")
            return redirect('pet_detail', pk=self.object.pk)

        # Handle inquiry form submission
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.pet = self.object
            if request.user.is_authenticated:
                inquiry.adopter = request.user
            inquiry.save()
            messages.success(request, "Your inquiry was successfully sent to the owner!")
            return redirect('pet_detail', pk=self.object.pk)
        
        context = self.get_context_data()
        context['inquiry_form'] = form
        messages.error(request, "Please check the form details and resubmit.")
        return render(request, self.template_name, context)


class RegisterView(View):
    template_name = 'register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = UserRegisterForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}! Your account has been created.")
            return redirect('home')
        messages.error(request, "Registration failed. Please resolve form errors.")
        return render(request, self.template_name, {'form': form})


class CustomLogoutView(View):
    def get(self, request):
        logout(request)
        messages.info(request, "You have logged out successfully.")
        return redirect('home')
        
    def post(self, request):
        logout(request)
        messages.info(request, "You have logged out successfully.")
        return redirect('home')


class ProfileView(LoginRequiredMixin, View):
    template_name = 'profile.html'

    def get(self, request):
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)
        
        # User listings
        my_listings = PetListing.objects.filter(owner=request.user)
        # Inquiries made by the user
        my_inquiries = Inquiry.objects.filter(adopter=request.user)
        
        context = {
            'user_form': user_form,
            'profile_form': profile_form,
            'my_listings': my_listings,
            'my_inquiries': my_inquiries,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect('profile')
            
        my_listings = PetListing.objects.filter(owner=request.user)
        my_inquiries = Inquiry.objects.filter(adopter=request.user)
        
        context = {
            'user_form': user_form,
            'profile_form': profile_form,
            'my_listings': my_listings,
            'my_inquiries': my_inquiries,
        }
        messages.error(request, "Could not update profile. Please verify your inputs.")
        return render(request, self.template_name, context)


class PetCreateView(LoginRequiredMixin, CreateView):
    model = PetListing
    form_class = PetListingForm
    template_name = 'pet_form.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['image_formset'] = PetImageFormSet(self.request.POST, self.request.FILES)
        else:
            context['image_formset'] = PetImageFormSet()
        context['title'] = "Create Pet Listing"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        image_formset = context['image_formset']
        
        form.instance.owner = self.request.user
        
        if image_formset.is_valid():
            self.object = form.save()
            image_formset.instance = self.object
            image_formset.save()
            messages.success(self.request, f"Pet listing for '{self.object.name}' has been created!")
            return redirect('pet_detail', pk=self.object.pk)
        else:
            messages.error(self.request, "Failed to upload gallery images. Please check file sizes or format.")
            return self.form_invalid(form)


class PetUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = PetListing
    form_class = PetListingForm
    template_name = 'pet_form.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['image_formset'] = PetImageFormSet(self.request.POST, self.request.FILES, instance=self.object)
        else:
            context['image_formset'] = PetImageFormSet(instance=self.object)
        context['title'] = f"Edit {self.object.name}'s Listing"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        image_formset = context['image_formset']
        
        if image_formset.is_valid():
            self.object = form.save()
            image_formset.save()
            messages.success(self.request, f"Pet listing for '{self.object.name}' has been updated!")
            return redirect('pet_detail', pk=self.object.pk)
        else:
            messages.error(self.request, "Failed to upload gallery images. Please check details.")
            return self.form_invalid(form)

    def test_func(self):
        pet = self.get_object()
        return self.request.user == pet.owner


class OwnerDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # All pets listed by the current owner
        my_pets = PetListing.objects.filter(owner=self.request.user).prefetch_related('inquiries')
        context['my_pets'] = my_pets
        return context


class InquiryStatusUpdateView(LoginRequiredMixin, UserPassesTestMixin, View):
    def post(self, request, pk, action):
        inquiry = get_object_or_404(Inquiry, pk=pk)
        pet = inquiry.pet
        
        if action == 'accept':
            inquiry.status = 'Accepted'
            messages.success(request, f"Inquiry from {inquiry.name} has been Accepted!")
        elif action == 'reject':
            inquiry.status = 'Rejected'
            messages.warning(request, f"Inquiry from {inquiry.name} has been Rejected.")
        else:
            inquiry.status = 'Pending'
            
        inquiry.save()
        return redirect('owner_dashboard')

    def test_func(self):
        inquiry = get_object_or_404(Inquiry, pk=self.kwargs['pk'])
        return self.request.user == inquiry.pet.owner


class VerifyOwnerView(LoginRequiredMixin, View):
    def post(self, request):
        profile = request.user.profile
        # Toggle verification status
        profile.email_verified = True
        profile.phone_verified = True
        profile.save()
        messages.success(request, "Your contact details (email and phone) are now verified! A verified badge will display on your listings.")
        return redirect('profile')


class ReportListingView(LoginRequiredMixin, View):
    template_name = 'report.html'

    def get(self, request, pk):
        pet = get_object_or_404(PetListing, pk=pk)
        form = ReportForm()
        return render(request, self.template_name, {'form': form, 'pet': pet})

    def post(self, request, pk):
        pet = get_object_or_404(PetListing, pk=pk)
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.pet = pet
            report.reporter = request.user
            report.save()
            messages.success(request, f"Thank you for reporting this listing. We will review details for '{pet.name}' shortly.")
            return redirect('pet_detail', pk=pet.pk)
        messages.error(request, "Failed to submit report. Please review form entries.")
        return render(request, self.template_name, {'form': form, 'pet': pet})
