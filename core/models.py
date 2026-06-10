from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# Selection Choices
PET_TYPES = [
    ('Dog', 'Dog'),
    ('Cat', 'Cat'),
    ('Bird', 'Bird'),
    ('Rabbit', 'Rabbit'),
    ('Others', 'Others'),
]

GENDER_CHOICES = [
    ('Male', 'Male'),
    ('Female', 'Female'),
    ('Unknown', 'Unknown'),
]

STATUS_CHOICES = [
    ('Available', 'Available'),
    ('Under Review', 'Under Review'),
    ('Adopted', 'Adopted'),
]

VACCINATION_CHOICES = [
    ('Fully Vaccinated', 'Fully Vaccinated'),
    ('Partially Vaccinated', 'Partially Vaccinated'),
    ('Not Vaccinated', 'Not Vaccinated'),
    ('Unknown', 'Unknown'),
]

STERILIZATION_CHOICES = [
    ('Neutered/Spayed', 'Neutered/Spayed'),
    ('Not Neutered/Spayed', 'Not Neutered/Spayed'),
    ('Unknown', 'Unknown'),
]

ENERGY_CHOICES = [
    ('Low', 'Low'),
    ('Medium', 'Medium'),
    ('High', 'High'),
]

TRAINING_CHOICES = [
    ('Not Trained', 'Not Trained'),
    ('Basic Training', 'Basic Training'),
    ('Well Trained', 'Well Trained'),
]

EXPERIENCE_CHOICES = [
    ('No experience required', 'No experience required'),
    ('Some experience required', 'Some experience required'),
    ('Experienced owner required', 'Experienced owner required'),
]

INQUIRY_STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Accepted', 'Accepted'),
    ('Rejected', 'Rejected'),
]

REPORT_REASON_CHOICES = [
    ('Fake Listing', 'Fake Listing'),
    ('Abuse', 'Abuse'),
    ('Spam', 'Spam'),
    ('Other', 'Other'),
]


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    city = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def is_verified(self):
        return self.email_verified or self.phone_verified


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


class PetListing(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pets')
    name = models.CharField(max_length=100)
    pet_type = models.CharField(max_length=20, choices=PET_TYPES)
    breed = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    age_display = models.CharField(max_length=50, help_text="e.g. 2 years, 3 months")
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, help_text="Weight in kilograms")
    location = models.CharField(max_length=150, help_text="City or area name")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')
    
    # Health Info
    vaccination_status = models.CharField(max_length=30, choices=VACCINATION_CHOICES)
    sterilization_status = models.CharField(max_length=30, choices=STERILIZATION_CHOICES)
    medical_conditions = models.TextField(blank=True, help_text="List any ongoing health/medical conditions")
    health_summary = models.TextField(blank=True, help_text="General summary of health status")
    
    # Lifestyle/Behavior
    diet_info = models.TextField(blank=True, help_text="Dietary preference or needs")
    habits_behavior = models.TextField(blank=True, help_text="Daily habits, behavioral details")
    temperament = models.CharField(max_length=200, help_text="e.g. Playful, calm, protective, friendly")
    energy_level = models.CharField(max_length=10, choices=ENERGY_CHOICES)
    training_status = models.CharField(max_length=30, choices=TRAINING_CHOICES)
    good_with_children = models.BooleanField(default=False)
    good_with_pets = models.BooleanField(default=False)
    adoption_reason = models.TextField(help_text="Why is the pet being rehomed?")

    # Media
    featured_image = models.ImageField(upload_to='pets/')
    
    # Description Details
    personality = models.TextField(help_text="Detailed explanation of pet's personality")
    daily_routine = models.TextField(help_text="Standard daily schedule/routine")
    likes_dislikes = models.TextField(help_text="What does the pet enjoy or dislike?")
    special_care = models.TextField(blank=True, help_text="Special requirements/care info if any")
    additional_info = models.TextField(blank=True, help_text="Any other comments")

    # Adopter Requirements
    experience_required = models.CharField(max_length=30, choices=EXPERIENCE_CHOICES)
    first_time_allowed = models.BooleanField(default=True)
    children_allowed = models.BooleanField(default=True)
    other_pets_allowed = models.BooleanField(default=True)
    indoor_only = models.BooleanField(default=False)
    large_space_required = models.BooleanField(default=False)
    outdoor_access_required = models.BooleanField(default=False)
    additional_requirements = models.TextField(blank=True, help_text="Custom adopter requirements details")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.breed})"


class PetImage(models.Model):
    pet = models.ForeignKey(PetListing, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='pet_gallery/')

    def __str__(self):
        return f"Image for {self.pet.name}"


class Inquiry(models.Model):
    pet = models.ForeignKey(PetListing, on_delete=models.CASCADE, related_name='inquiries')
    adopter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inquiries', null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField()
    status = models.CharField(max_length=15, choices=INQUIRY_STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Inquiry by {self.name} for {self.pet.name}"


class Report(models.Model):
    pet = models.ForeignKey(PetListing, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports_filed')
    reason = models.CharField(max_length=20, choices=REPORT_REASON_CHOICES)
    details = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report on {self.pet.name} - Reason: {self.reason}"
