from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from core.models import Profile, PetListing, Inquiry

class PetAdoptionTestCase(TestCase):
    def setUp(self):
        # Create Test Users
        self.owner = User.objects.create_user(username='testowner', password='password123', email='owner@test.com')
        self.adopter = User.objects.create_user(username='testadopter', password='password123', email='adopter@test.com')
        
        # Create a Pet Listing
        self.pet = PetListing.objects.create(
            owner=self.owner,
            name='Buddy',
            pet_type='Dog',
            breed='Labrador',
            gender='Male',
            age_display='1 year',
            weight_kg=25.0,
            location='London',
            status='Available',
            vaccination_status='Fully Vaccinated',
            sterilization_status='Neutered/Spayed',
            temperament='Friendly',
            energy_level='High',
            training_status='Basic Training',
            adoption_reason='No space',
            featured_image='test_image.jpg',
            personality='Friendly pup',
            daily_routine='Walk twice a day',
            likes_dislikes='Likes bones',
            experience_required='No experience required'
        )

    def test_profile_signal_creates_profile(self):
        """Test that Profile model is automatically created when a User is created."""
        user = User.objects.create_user(username='newuser', password='password123')
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(user.profile.city, '')

    def test_pet_listing_creation(self):
        """Test that PetListing is saved correctly with correct parameters."""
        self.assertEqual(self.pet.name, 'Buddy')
        self.assertEqual(self.pet.owner, self.owner)
        self.assertEqual(self.pet.status, 'Available')
        self.assertEqual(str(self.pet), 'Buddy (Labrador)')

    def test_browse_search_filter(self):
        """Test that searching and filtering matches expected outputs."""
        response = self.client.get(reverse('browse'), {'q': 'Buddy'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Buddy')
        
        # Search wrong term
        response = self.client.get(reverse('browse'), {'q': 'CatName'})
        self.assertNotContains(response, 'Buddy')

        # Filter by type
        response = self.client.get(reverse('browse'), {'pet_type': 'Dog'})
        self.assertContains(response, 'Buddy')

        # Filter by other type
        response = self.client.get(reverse('browse'), {'pet_type': 'Cat'})
        self.assertNotContains(response, 'Buddy')

    def test_inquiry_submission(self):
        """Test that submitting an inquiry on a listing succeeds and registers correct records."""
        url = reverse('pet_detail', kwargs={'pk': self.pet.pk})
        
        # Adopter logs in to submit
        self.client.login(username='testadopter', password='password123')
        
        response = self.client.post(url, {
            'name': 'Charlie Test',
            'email': 'charlie@test.com',
            'phone': '1234567890',
            'message': 'Hi, I would love to adopt Buddy.'
        })
        
        # Verify inquiry is in database
        self.assertEqual(Inquiry.objects.count(), 1)
        inquiry = Inquiry.objects.first()
        self.assertEqual(inquiry.pet, self.pet)
        self.assertEqual(inquiry.adopter, self.adopter)
        self.assertEqual(inquiry.name, 'Charlie Test')
        self.assertEqual(inquiry.status, 'Pending')
