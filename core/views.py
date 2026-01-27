from django.shortcuts import redirect, render
from django.views import View
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib import messages
from django.conf import settings
from .forms import ProfileForm
from .models import Movie, Profile


class Home(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(to='/profile/')
        return render(request, 'index.html')


@method_decorator(login_required, name='dispatch')
class ProfileList(View):
    def get(self, request, *args, **kwargs):
        profiles = request.user.profiles.all()
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)
        can_create = profiles.count() < max_profiles

        return render(request, 'profileList.html', {
            'profiles': profiles,
            'can_create': can_create,
            'max_profiles': max_profiles
        })


@method_decorator(login_required, name='dispatch')
class ProfileCreate(View):
    def get(self, request, *args, **kwargs):
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)

        if request.user.profiles.count() >= max_profiles:
            messages.error(request, f'Has alcanzado el límite máximo de {max_profiles} perfiles.')
            return redirect('core:profile_list')

        form = ProfileForm()
        return render(request, 'profileCreate.html', {
            'form': form
        })

    def post(self, request, *args, **kwargs):
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)

        if request.user.profiles.count() >= max_profiles:
            messages.error(request, f'Has alcanzado el límite máximo de {max_profiles} perfiles.')
            return redirect('core:profile_list')

        form = ProfileForm(request.POST or None)

        if form.is_valid():
            profile = Profile.objects.create(**form.cleaned_data)
            if profile:
                request.user.profiles.add(profile)
                messages.success(request, f'Perfil "{profile.name}" creado exitosamente.')
                return redirect(f'/watch/{profile.uuid}')

        return render(request, 'profileCreate.html', {
            'form': form
        })


@method_decorator(login_required, name='dispatch')
class Watch(View):
    def get(self, request, profile_id, *args, **kwargs):
        try:
            profile = Profile.objects.get(uuid=profile_id)

            if profile not in request.user.profiles.all():
                messages.error(request, 'No tienes acceso a este perfil.')
                return redirect(to='core:profile_list')

            movies = Movie.objects.filter(age_limit=profile.age_limit)
            showcase = movies.first()

            return render(request, 'movieList.html', {
                'movies': movies,
                'show_case': showcase,
                'profile': profile
            })
        except Profile.DoesNotExist:
            messages.error(request, 'El perfil no existe.')
            return redirect(to='core:profile_list')


@method_decorator(login_required, name='dispatch')
class ShowMovieDetail(View):
    def get(self, request, movie_id, *args, **kwargs):
        try:
            movie = Movie.objects.get(uuid=movie_id)
            return render(request, 'movieDetail.html', {
                'movie': movie
            })
        except Movie.DoesNotExist:
            messages.error(request, 'La película no existe.')
            return redirect('core:profile_list')


@method_decorator(login_required, name='dispatch')
class ShowMovie(View):
    def get(self, request, movie_id, *args, **kwargs):
        try:
            movie = Movie.objects.get(uuid=movie_id)
            videos = movie.videos.values()

            return render(request, 'showMovie.html', {
                'movie': list(videos),
                'movie_title': movie.title
            })
        except Movie.DoesNotExist:
            messages.error(request, 'La película no existe.')
            return redirect('core:profile_list')


def custom_404(request, exception):
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    return render(request, 'errors/500.html', status=500)
