from django.db import migrations


def m2m_to_fk(apps, schema_editor):
    """Paso 2/3: copia las relaciones ManyToMany a las nuevas ForeignKey.

    - Un perfil compartido entre varios usuarios se duplica para cada usuario extra.
    - Un perfil sin usuario no era accesible por nadie y se elimina.
    - Un video usado en varias películas se duplica para cada película extra.
    - El orden de los episodios es el que se usaba hasta ahora (por id del video).
    """
    Profile = apps.get_model('core', 'Profile')
    Video = apps.get_model('core', 'Video')
    Movie = apps.get_model('core', 'Movie')
    UserProfiles = apps.get_model('core', 'CustomUser').profiles.through
    MovieVideos = Movie.videos.through

    for profile in Profile.objects.all():
        owner_ids = list(UserProfiles.objects.filter(profile_id=profile.pk)
                         .order_by('id').values_list('customuser_id', flat=True))
        if not owner_ids:
            profile.delete()
            continue
        profile.user_id = owner_ids[0]
        profile.save(update_fields=['user'])
        for extra_owner_id in owner_ids[1:]:
            Profile.objects.create(user_id=extra_owner_id, name=profile.name, age_limit=profile.age_limit)

    assigned = set()
    for movie in Movie.objects.order_by('id'):
        video_ids = MovieVideos.objects.filter(movie_id=movie.pk).order_by('video_id').values_list('video_id', flat=True)
        for position, video_id in enumerate(video_ids):
            video = Video.objects.get(pk=video_id)
            if video_id in assigned:
                Video.objects.create(movie_id=movie.pk, order=position, title=video.title, file=video.file)
            else:
                video.movie_id = movie.pk
                video.order = position
                video.save(update_fields=['movie', 'order'])
                assigned.add(video_id)


def fk_to_m2m(apps, schema_editor):
    Profile = apps.get_model('core', 'Profile')
    Video = apps.get_model('core', 'Video')
    UserProfiles = apps.get_model('core', 'CustomUser').profiles.through
    MovieVideos = apps.get_model('core', 'Movie').videos.through

    UserProfiles.objects.bulk_create([
        UserProfiles(customuser_id=p.user_id, profile_id=p.pk)
        for p in Profile.objects.exclude(user__isnull=True)
    ])
    MovieVideos.objects.bulk_create([
        MovieVideos(movie_id=v.movie_id, video_id=v.pk)
        for v in Video.objects.exclude(movie__isnull=True)
    ])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_profile_user_video_movie_order'),
    ]

    operations = [
        migrations.RunPython(m2m_to_fk, fk_to_m2m),
    ]
