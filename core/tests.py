from django.test import TestCase, Client
from django.urls import reverse
from django.conf import settings
from .models import CustomUser, Profile, Movie, Video
import uuid


class CustomUserModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_user_creation(self):
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertTrue(self.user.check_password('testpass123'))

    def test_user_profiles_relationship(self):
        profile = Profile.objects.create(name='Test Profile', age_limit='All')
        self.user.profiles.add(profile)
        self.assertIn(profile, self.user.profiles.all())


class ProfileModelTest(TestCase):
    def setUp(self):
        self.profile = Profile.objects.create(
            name='Test Profile',
            age_limit='All'
        )

    def test_profile_creation(self):
        self.assertEqual(self.profile.name, 'Test Profile')
        self.assertEqual(self.profile.age_limit, 'All')
        self.assertIsNotNone(self.profile.uuid)

    def test_profile_str(self):
        self.assertEqual(str(self.profile), 'Test Profile All')

    def test_profile_uuid_unique(self):
        profile2 = Profile.objects.create(name='Another Profile', age_limit='Kids')
        self.assertNotEqual(self.profile.uuid, profile2.uuid)


class MovieModelTest(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title='Test Movie',
            description='A test movie description',
            type='single',
            age_limit='All'
        )

    def test_movie_creation(self):
        self.assertEqual(self.movie.title, 'Test Movie')
        self.assertEqual(self.movie.type, 'single')
        self.assertIsNotNone(self.movie.uuid)

    def test_movie_str(self):
        self.assertEqual(str(self.movie), 'Test Movie')

    def test_movie_videos_relationship(self):
        video = Video.objects.create(title='Test Video', file='http://example.com/video.mp4')
        self.movie.videos.add(video)
        self.assertIn(video, self.movie.videos.all())


class VideoModelTest(TestCase):
    def test_video_creation(self):
        video = Video.objects.create(
            title='Test Video',
            file='http://example.com/video.mp4'
        )
        self.assertEqual(video.title, 'Test Video')
        self.assertEqual(str(video), 'Test Video')


class HomeViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_home_unauthenticated(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_home_authenticated_redirects(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/')
        self.assertRedirects(response, '/profile/')


class ProfileViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_profile_list_view(self):
        response = self.client.get('/profile/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profileList.html')

    def test_profile_create_view_get(self):
        response = self.client.get('/profile/create/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profileCreate.html')

    def test_profile_create_view_post(self):
        response = self.client.post('/profile/create/', {
            'name': 'New Profile',
            'age_limit': 'All'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after creation
        self.assertTrue(Profile.objects.filter(name='New Profile').exists())

    def test_profile_limit(self):
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)

        # Create max profiles
        for i in range(max_profiles):
            profile = Profile.objects.create(name=f'Profile {i}', age_limit='All')
            self.user.profiles.add(profile)

        # Try to create one more
        response = self.client.get('/profile/create/')
        self.assertRedirects(response, '/profile/')


class WatchViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.profile = Profile.objects.create(name='Test Profile', age_limit='All')
        self.user.profiles.add(self.profile)
        self.client.login(username='testuser', password='testpass123')

    def test_watch_view_own_profile(self):
        response = self.client.get(f'/watch/{self.profile.uuid}/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'movieList.html')

    def test_watch_view_other_profile(self):
        other_profile = Profile.objects.create(name='Other Profile', age_limit='All')
        response = self.client.get(f'/watch/{other_profile.uuid}/')
        self.assertRedirects(response, '/profile/')

    def test_watch_view_nonexistent_profile(self):
        fake_uuid = uuid.uuid4()
        response = self.client.get(f'/watch/{fake_uuid}/')
        self.assertRedirects(response, '/profile/')


class MovieViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.movie = Movie.objects.create(
            title='Test Movie',
            type='single',
            age_limit='All'
        )
        self.video = Video.objects.create(title='Test Video', file='http://example.com/video.mp4')
        self.movie.videos.add(self.video)
        self.client.login(username='testuser', password='testpass123')

    def test_movie_detail_view(self):
        response = self.client.get(f'/movie/detail/{self.movie.uuid}/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'movieDetail.html')

    def test_movie_play_view(self):
        response = self.client.get(f'/movie/play/{self.movie.uuid}/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'showMovie.html')

    def test_movie_detail_nonexistent(self):
        fake_uuid = uuid.uuid4()
        response = self.client.get(f'/movie/detail/{fake_uuid}/')
        self.assertRedirects(response, '/profile/')


class AgeFilterTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.kids_profile = Profile.objects.create(name='Kids Profile', age_limit='Kids')
        self.all_profile = Profile.objects.create(name='All Profile', age_limit='All')
        self.user.profiles.add(self.kids_profile)
        self.user.profiles.add(self.all_profile)

        self.kids_movie = Movie.objects.create(title='Kids Movie', type='single', age_limit='Kids')
        self.all_movie = Movie.objects.create(title='All Movie', type='single', age_limit='All')

        self.client.login(username='testuser', password='testpass123')

    def test_kids_profile_sees_only_kids_movies(self):
        response = self.client.get(f'/watch/{self.kids_profile.uuid}/')
        movies = response.context['movies']
        self.assertIn(self.kids_movie, movies)
        self.assertNotIn(self.all_movie, movies)

    def test_all_profile_sees_only_all_movies(self):
        response = self.client.get(f'/watch/{self.all_profile.uuid}/')
        movies = response.context['movies']
        self.assertIn(self.all_movie, movies)
        self.assertNotIn(self.kids_movie, movies)
