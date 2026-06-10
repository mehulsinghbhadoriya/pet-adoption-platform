from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, PetListing, PetImage, Inquiry, Report

class UserRegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, help_text="Required.")
    last_name = forms.CharField(max_length=30, required=True, help_text="Required.")
    email = forms.EmailField(required=True, help_text="Required for notifications.")
    city = forms.CharField(max_length=100, required=False, help_text="Where are you located?")
    phone = forms.CharField(max_length=20, required=False, help_text="For adopter contact.")
    avatar = forms.ImageField(required=False, help_text="Upload a profile photo.")

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile = user.profile
            profile.city = self.cleaned_data['city']
            profile.phone = self.cleaned_data['phone']
            if self.cleaned_data['avatar']:
                profile.avatar = self.cleaned_data['avatar']
            profile.save()
        return user


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'city', 'phone']


class PetListingForm(forms.ModelForm):
    class Meta:
        model = PetListing
        exclude = ['owner', 'created_at', 'updated_at']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Pet Name'}),
            'breed': forms.TextInput(attrs={'placeholder': 'e.g. Golden Retriever, Siamese'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, State'}),
            'age_display': forms.TextInput(attrs={'placeholder': 'e.g. 2 years, 3 months'}),
            'weight_kg': forms.NumberInput(attrs={'step': '0.1', 'placeholder': 'Weight in kg'}),
            'temperament': forms.TextInput(attrs={'placeholder': 'e.g. Friendly, energetic, calm'}),
            
            # Textareas
            'medical_conditions': forms.Textarea(attrs={'rows': 2, 'placeholder': 'N/A or list health concerns...'}),
            'health_summary': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Overall health status...'}),
            'diet_info': forms.Textarea(attrs={'rows': 2, 'placeholder': 'What does your pet eat?'}),
            'habits_behavior': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Sleeping habits, routine, behaviors...'}),
            'adoption_reason': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Why are you rehoming this pet?'}),
            
            'personality': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your pet\'s character...'}),
            'daily_routine': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe a typical day...'}),
            'likes_dislikes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What makes them happy or scared?'}),
            'special_care': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Medication or specific handling needed...'}),
            'additional_info': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Anything else to add?'}),
            'additional_requirements': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any other adopter criteria...'}),
        }


class PetImageForm(forms.ModelForm):
    class Meta:
        model = PetImage
        fields = ['image']


# Inline formset for multiple pet images (secondary images)
PetImageFormSet = forms.inlineformset_factory(
    PetListing, 
    PetImage, 
    form=PetImageForm, 
    extra=3, 
    can_delete=True
)


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ['name', 'email', 'phone', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your Full Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Your Email Address'}),
            'phone': forms.TextInput(attrs={'placeholder': 'Your Phone Number'}),
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell the owner why you are interested in adopting...'}),
        }


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['reason', 'details']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Provide specific details about the fake listing, spam, or abuse...'}),
        }
