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
        profile = Profile.objects.create(user=self.user, name='Test Profile', age_limit='All')
        self.assertIn(profile, self.user.profiles.all())

    def test_deleting_user_deletes_profiles(self):
        Profile.objects.create(user=self.user, name='Test Profile', age_limit='All')
        self.user.delete()
        self.assertFalse(Profile.objects.exists())


class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='owner', email='owner@example.com', password='testpass123'
        )
        self.profile = Profile.objects.create(
            user=self.user,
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
        profile2 = Profile.objects.create(user=self.user, name='Another Profile', age_limit='Kids')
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
        video = Video.objects.create(movie=self.movie, title='Test Video', file='http://example.com/video.mp4')
        self.assertIn(video, self.movie.videos.all())

    def test_deleting_movie_deletes_videos(self):
        Video.objects.create(movie=self.movie, title='Test Video', file='http://example.com/video.mp4')
        self.movie.delete()
        self.assertFalse(Video.objects.exists())


class VideoModelTest(TestCase):
    def test_video_creation(self):
        video = Video.objects.create(
            title='Test Video',
            file='http://example.com/video.mp4'
        )
        self.assertEqual(video.title, 'Test Video')
        self.assertEqual(str(video), 'Test Video')

    def test_video_without_title_str(self):
        video = Video.objects.create(title=None, file='http://example.com/video.mp4')
        self.assertEqual(str(video), f'Video #{video.pk}')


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
        self.assertTrue(Profile.objects.filter(name='New Profile', user=self.user).exists())

    def test_profile_limit(self):
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)

        # Create max profiles
        for i in range(max_profiles):
            Profile.objects.create(user=self.user, name=f'Profile {i}', age_limit='All')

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
        self.profile = Profile.objects.create(user=self.user, name='Test Profile', age_limit='All')
        self.client.login(username='testuser', password='testpass123')

    def test_watch_view_own_profile(self):
        response = self.client.get(f'/watch/{self.profile.uuid}/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'movieList.html')

    def test_watch_view_other_profile(self):
        other_user = CustomUser.objects.create_user(username='other', email='other@example.com', password='x')
        other_profile = Profile.objects.create(user=other_user, name='Other Profile', age_limit='All')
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
        self.video = Video.objects.create(movie=self.movie, title='Test Video', file='http://example.com/video.mp4')
        self.profile = Profile.objects.create(user=self.user, name='Test Profile', age_limit='All')
        self.client.login(username='testuser', password='testpass123')
        # Elegir el perfil activo (se guarda en la sesión)
        self.client.get(f'/watch/{self.profile.uuid}/')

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
        self.assertRedirects(response, f'/watch/{self.profile.uuid}/')

    def test_movie_views_require_active_profile(self):
        client = Client()
        client.login(username='testuser', password='testpass123')
        for url in (f'/movie/detail/{self.movie.uuid}/', f'/movie/play/{self.movie.uuid}/'):
            self.assertRedirects(client.get(url), '/profile/')

    def test_active_profile_of_another_user_is_ignored(self):
        other_user = CustomUser.objects.create_user(username='other', email='other@example.com', password='x')
        other_profile = Profile.objects.create(user=other_user, name='Other', age_limit='All')
        session = self.client.session
        session['active_profile_uuid'] = str(other_profile.uuid)
        session.save()
        response = self.client.get(f'/movie/detail/{self.movie.uuid}/')
        self.assertRedirects(response, '/profile/')

    def test_episodes_have_stable_order_in_detail_and_player(self):
        series = Movie.objects.create(title='Serie', type='seasonal', age_limit='All')
        # Se crean en orden inverso: manda el campo "order", no el id
        episodes = [
            Video.objects.create(movie=series, order=i, title=f'Ep {i}', file=f'http://example.com/{i}.mp4')
            for i in (3, 2, 1)
        ][::-1]

        detail = self.client.get(f'/movie/detail/{series.uuid}/')
        self.assertEqual(list(detail.context['episodes']), episodes)

        player = self.client.get(f'/movie/play/{series.uuid}/')
        self.assertEqual([v['title'] for v in player.context['movie']], ['Ep 1', 'Ep 2', 'Ep 3'])


class InvalidUuidTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='testuser', email='test@example.com', password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_invalid_uuid_returns_404_not_500(self):
        for url in ('/watch/abc/', '/movie/detail/abc/', '/movie/play/abc/'):
            self.assertEqual(self.client.get(url).status_code, 404, url)


class AgeFilterTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.kids_profile = Profile.objects.create(user=self.user, name='Kids Profile', age_limit='Kids')
        self.all_profile = Profile.objects.create(user=self.user, name='All Profile', age_limit='All')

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

    def test_movie_without_age_limit_is_shown_to_all_profiles(self):
        unrated = Movie.objects.create(title='Sin clasificar', type='single', age_limit=None)
        all_movies = self.client.get(f'/watch/{self.all_profile.uuid}/').context['movies']
        kids_movies = self.client.get(f'/watch/{self.kids_profile.uuid}/').context['movies']
        self.assertIn(unrated, all_movies)
        self.assertNotIn(unrated, kids_movies)

    def test_kids_profile_cannot_open_all_movie_by_url(self):
        self.client.get(f'/watch/{self.kids_profile.uuid}/')
        for url in (f'/movie/detail/{self.all_movie.uuid}/', f'/movie/play/{self.all_movie.uuid}/'):
            self.assertRedirects(self.client.get(url), f'/watch/{self.kids_profile.uuid}/')

    def test_kids_profile_can_open_kids_movie(self):
        self.client.get(f'/watch/{self.kids_profile.uuid}/')
        response = self.client.get(f'/movie/detail/{self.kids_movie.uuid}/')
        self.assertEqual(response.status_code, 200)


class AdminDisplayTest(TestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create_superuser(
            username='admin', email='admin@example.com', password='testpass123'
        )
        self.client.login(username='admin', password='testpass123')

    def test_admin_lists_render(self):
        movie = Movie.objects.create(title='<b>Peli</b>', type='single', age_limit='Kids')
        Video.objects.create(movie=movie, title=None, file='http://example.com/v.mp4')
        user = CustomUser.objects.create_user(username='u', email='u@example.com', password='x')
        Profile.objects.create(user=user, name='P', age_limit='Kids')
        for url in ('/admin/core/movie/', '/admin/core/video/', '/admin/core/profile/',
                    '/admin/core/customuser/', f'/admin/core/movie/{movie.pk}/change/',
                    f'/admin/core/customuser/{user.pk}/change/'):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
        # El título de la película se escapa en la columna "Movie"
        response = self.client.get('/admin/core/video/')
        self.assertContains(response, '&lt;b&gt;Peli&lt;/b&gt;')


class ProfileCreateFormTest(TestCase):
    def test_cannot_assign_profile_to_another_user(self):
        user = CustomUser.objects.create_user(username='a', email='a@example.com', password='testpass123')
        victim = CustomUser.objects.create_user(username='b', email='b@example.com', password='testpass123')
        self.client.login(username='a', password='testpass123')
        self.client.post('/profile/create/', {'name': 'X', 'age_limit': 'All', 'user': victim.pk})
        self.assertEqual(Profile.objects.get(name='X').user, user)
