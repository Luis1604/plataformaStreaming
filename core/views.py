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
            'form': form,
            'max_profiles': max_profiles,
            'profile_count': request.user.profiles.count(),
        })

    def post(self, request, *args, **kwargs):
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)

        if request.user.profiles.count() >= max_profiles:
            messages.error(request, f'Has alcanzado el límite máximo de {max_profiles} perfiles.')
            return redirect('core:profile_list')

        form = ProfileForm(request.POST or None)

        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, f'Perfil "{profile.name}" creado exitosamente.')
            return redirect('core:watch', profile_id=profile.uuid)

        return render(request, 'profileCreate.html', {
            'form': form,
            'max_profiles': max_profiles,
            'profile_count': request.user.profiles.count(),
        })


ACTIVE_PROFILE_SESSION_KEY = 'active_profile_uuid'


def get_active_profile(request):
    """Perfil elegido en /watch/ y guardado en sesión, solo si es del usuario."""
    profile_uuid = request.session.get(ACTIVE_PROFILE_SESSION_KEY)
    if not profile_uuid:
        return None
    return request.user.profiles.filter(uuid=profile_uuid).first()


def get_movie_for_active_profile(request, movie_id):
    """Devuelve (película, None) o (None, redirect) si no está permitida."""
    profile = get_active_profile(request)
    if profile is None:
        messages.error(request, 'Selecciona un perfil para continuar.')
        return None, redirect('core:profile_list')

    movie = Movie.objects.for_profile(profile).filter(uuid=movie_id).first()
    if movie is None:
        messages.error(request, 'La película no existe o no está disponible para este perfil.')
        return None, redirect('core:watch', profile_id=profile.uuid)

    return movie, None


@method_decorator(login_required, name='dispatch')
class Watch(View):
    def get(self, request, profile_id, *args, **kwargs):
        profile = request.user.profiles.filter(uuid=profile_id).first()
        if profile is None:
            if Profile.objects.filter(uuid=profile_id).exists():
                messages.error(request, 'No tienes acceso a este perfil.')
            else:
                messages.error(request, 'El perfil no existe.')
            return redirect(to='core:profile_list')

        request.session[ACTIVE_PROFILE_SESSION_KEY] = str(profile.uuid)

        movies = Movie.objects.for_profile(profile)
        showcase = movies.first()

        return render(request, 'movieList.html', {
            'movies': movies,
            'show_case': showcase,
            'profile': profile
        })


@method_decorator(login_required, name='dispatch')
class ShowMovieDetail(View):
    def get(self, request, movie_id, *args, **kwargs):
        movie, error_response = get_movie_for_active_profile(request, movie_id)
        if error_response:
            return error_response

        return render(request, 'movieDetail.html', {
            'movie': movie,
            'episodes': movie.episodes(),
        })


@method_decorator(login_required, name='dispatch')
class ShowMovie(View):
    def get(self, request, movie_id, *args, **kwargs):
        movie, error_response = get_movie_for_active_profile(request, movie_id)
        if error_response:
            return error_response

        # Mismo orden que la lista de episodios del detalle (?epi=<índice>)
        videos = movie.episodes().values('title', 'file')

        return render(request, 'showMovie.html', {
            'movie': list(videos),
            'movie_title': movie.title
        })


def custom_404(request, exception):
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    return render(request, 'errors/500.html', status=500)
