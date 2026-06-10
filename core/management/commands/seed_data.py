import io
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from core.models import Profile, PetListing, PetImage, Inquiry
from PIL import Image

class Command(BaseCommand):
    help = 'Seeds the database with sample users, profiles, pet listings, and inquiries.'

    def handle(self, *args, **options):
        self.stdout.write('Starting database seeding...')

        # 1. Helper to generate solid color mock images
        def generate_mock_image(color_rgb, filename):
            file_obj = io.BytesIO()
            img = Image.new('RGB', (800, 600), color=color_rgb)
            img.save(file_obj, format='JPEG')
            file_obj.seek(0)
            return ContentFile(file_obj.read(), name=filename)

        # 2. Create Users & Profiles
        self.stdout.write('Creating users and profiles...')
        
        # Admin / Superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'adminpass123')
            self.stdout.write('Created superuser (admin / adminpass123)')

        # Owner 1: Alice
        alice, created = User.objects.get_or_create(
            username='alice',
            email='alice@example.com',
            first_name='Alice',
            last_name='Smith'
        )
        if created:
            alice.set_password('pass123')
            alice.save()
            alice.profile.city = 'London'
            alice.profile.phone = '+44 7700 900077'
            alice.profile.email_verified = True
            alice.profile.save()

        # Owner 2: Bob
        bob, created = User.objects.get_or_create(
            username='bob',
            email='bob@example.com',
            first_name='Bob',
            last_name='Johnson'
        )
        if created:
            bob.set_password('pass123')
            bob.save()
            bob.profile.city = 'Manchester'
            bob.profile.phone = '+44 7700 900088'
            bob.profile.phone_verified = True
            bob.profile.save()

        # Adopter 1: Charlie
        charlie, created = User.objects.get_or_create(
            username='charlie',
            email='charlie@example.com',
            first_name='Charlie',
            last_name='Brown'
        )
        if created:
            charlie.set_password('pass123')
            charlie.save()
            charlie.profile.city = 'Bristol'
            charlie.profile.phone = '+44 7700 900099'
            charlie.profile.save()

        self.stdout.write('Users and profiles created successfully.')

        # 3. Create Pet Listings
        self.stdout.write('Creating pet listings...')
        
        # Check if listings already exist
        if PetListing.objects.exists():
            self.stdout.write('Pet listings already exist. Skipping listing creation.')
            return

        # Max the Dog (Listed by Alice)
        max_dog = PetListing.objects.create(
            owner=alice,
            name='Max',
            pet_type='Dog',
            breed='Golden Retriever',
            gender='Male',
            age_display='2 years',
            weight_kg=32.5,
            location='London',
            status='Available',
            vaccination_status='Fully Vaccinated',
            sterilization_status='Neutered/Spayed',
            medical_conditions='',
            health_summary='Max is in excellent health. Regular checkups are up to date.',
            diet_info='Eats high-quality dry kibble twice a day. Loves chicken treats.',
            habits_behavior='Very friendly, sleeps in his dog bed in the living room, loves morning walks.',
            temperament='Playful, loyal, highly sociable, and friendly.',
            energy_level='High',
            training_status='Well Trained',
            good_with_children=True,
            good_with_pets=True,
            adoption_reason='Moving to an apartment complex abroad that does not permit larger dogs.',
            featured_image=generate_mock_image((244, 164, 96), 'max_featured.jpg'), # Sandy brown color
            personality='Max is an incredibly affectionate Golden Retriever who loves fetching tennis balls. He greets everyone with a wagging tail and is highly intelligent.',
            daily_routine='Wakes up at 7 AM. 30-minute walk followed by breakfast. Plays in the backyard in the afternoon. Evening walk at 6 PM. Sleeps around 10 PM.',
            likes_dislikes='Likes: Squeaky toys, swimming, belly rubs. Dislikes: Thunderstorms and vacuum cleaners.',
            special_care='',
            additional_info='Requires at least one hour of exercise daily. Perfect family dog.',
            experience_required='Some experience required',
            first_time_allowed=True,
            children_allowed=True,
            other_pets_allowed=True,
            indoor_only=False,
            large_space_required=True,
            outdoor_access_required=True,
            additional_requirements='Must have a fenced backyard. Owner should be able to commit to active exercise routines.'
        )
        
        # Add gallery images for Max
        PetImage.objects.create(pet=max_dog, image=generate_mock_image((210, 180, 140), 'max_gallery_1.jpg'))
        PetImage.objects.create(pet=max_dog, image=generate_mock_image((245, 222, 179), 'max_gallery_2.jpg'))

        # Whiskers the Cat (Listed by Bob)
        whiskers_cat = PetListing.objects.create(
            owner=bob,
            name='Whiskers',
            pet_type='Cat',
            breed='Siamese',
            gender='Female',
            age_display='1 year',
            weight_kg=4.2,
            location='Manchester',
            status='Available',
            vaccination_status='Fully Vaccinated',
            sterilization_status='Neutered/Spayed',
            medical_conditions='',
            health_summary='De-wormed, microchipped, and vaccinated.',
            diet_info='Prefers wet food in the morning and dry kibble left out for snacking.',
            habits_behavior='Likes sleeping on high shelves or window sills. Very neat.',
            temperament='Calm, curious, slightly independent but vocal.',
            energy_level='Medium',
            training_status='Basic Training',
            good_with_children=True,
            good_with_pets=False,
            adoption_reason='Owner is developing severe cat allergies.',
            featured_image=generate_mock_image((128, 128, 128), 'whiskers_featured.jpg'), # Gray color
            personality='Whiskers is a sleek Siamese with beautiful blue eyes. She is very talkative and will tell you when it is dinner time. Once she warms up, she loves curling up on laps.',
            daily_routine='Spends most of the day sunbathing by the window. Active play sessions in the evening with feather toys.',
            likes_dislikes='Likes: Laser pointers, catnip, scratching posts. Dislikes: Water and sudden loud noises.',
            special_care='',
            additional_info='Best suited as the only pet in the household.',
            experience_required='No experience required',
            first_time_allowed=True,
            children_allowed=True,
            other_pets_allowed=False,
            indoor_only=True,
            large_space_required=False,
            outdoor_access_required=False,
            additional_requirements='Must keep indoors. Looking for an owner who appreciates Siamese personality traits.'
        )
        PetImage.objects.create(pet=whiskers_cat, image=generate_mock_image((220, 220, 220), 'whiskers_gallery_1.jpg'))

        # Oliver the Rabbit (Listed by Alice)
        oliver_rabbit = PetListing.objects.create(
            owner=alice,
            name='Oliver',
            pet_type='Rabbit',
            breed='Holland Lop',
            gender='Male',
            age_display='8 months',
            weight_kg=1.8,
            location='London',
            status='Under Review',
            vaccination_status='Partially Vaccinated',
            sterilization_status='Not Neutered/Spayed',
            medical_conditions='',
            health_summary='Healthy young rabbit, energetic.',
            diet_info='Timothy hay (unlimited), rabbit pellets, and leafy fresh greens daily.',
            habits_behavior='Litter trained. Likes chewing cardboard boxes.',
            temperament='Gentle, shy initially, but very sweet.',
            energy_level='Medium',
            training_status='Basic Training',
            good_with_children=False,
            good_with_pets=True,
            adoption_reason='Owners schedule has changed, leaving less time for supervised free roam.',
            featured_image=generate_mock_image((255, 228, 225), 'oliver_featured.jpg'), # Rose white color
            personality='Oliver is a gentle Holland Lop rabbit with floppy ears. He is a bit timid at first but will happily munch greens from your hands once comfortable.',
            daily_routine='Active early morning and late evening. Naps during the afternoon in his hidey-house.',
            likes_dislikes='Likes: Parsley, fresh hay, tunnels. Dislikes: Being picked up suddenly.',
            special_care='Needs bunny-proofed room for free roam.',
            additional_info='Requires chew toys to keep teeth healthy.',
            experience_required='Experienced owner required',
            first_time_allowed=False,
            children_allowed=False,
            other_pets_allowed=True,
            indoor_only=True,
            large_space_required=False,
            outdoor_access_required=False,
            additional_requirements='Needs bunny-proofed room, Timothy hay access, and no small kids.'
        )

        self.stdout.write('Pet listings created successfully.')

        # 4. Create Inquiries
        self.stdout.write('Creating inquiries...')
        
        # Charlie inquiries for Max the Dog
        Inquiry.objects.create(
            pet=max_dog,
            adopter=charlie,
            name='Charlie Brown',
            email='charlie@example.com',
            phone='+44 7700 900099',
            message='Hi Alice, I am very interested in adopting Max! I live in a house in Bristol with a large fenced garden. I have previous experience raising a Beagle and love outdoor runs. I can provide a very active and loving home for Max. Looking forward to hearing from you!',
            status='Pending'
        )
        
        # Charlie inquiries for Whiskers the Cat
        Inquiry.objects.create(
            pet=whiskers_cat,
            adopter=charlie,
            name='Charlie Brown',
            email='charlie@example.com',
            phone='+44 7700 900099',
            message='Hi Bob, Whiskers looks lovely. Is she comfortable staying home alone for standard working hours? I work from home 3 days a week. Thank you.',
            status='Pending'
        )

        self.stdout.write('Database seeded successfully!')
        self.stdout.write('Login Credentials for testing:')
        self.stdout.write(' - Alice (Owner): username=alice, password=pass123')
        self.stdout.write(' - Bob (Owner): username=bob, password=pass123')
        self.stdout.write(' - Charlie (Adopter): username=charlie, password=pass123')
        self.stdout.write(' - Admin (Superuser): username=admin, password=adminpass123')
