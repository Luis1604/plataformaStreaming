from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

AGE_CHOICES=(
    ('All','All'),
    ('Kids','Kids')
)

MOVIE_TYPE=(
    ('single','Single'),
    ('seasonal','Seasonal')
)

class CustomUser(AbstractUser):
    # Los perfiles se acceden con user.profiles (ForeignKey en Profile)
    pass


class Profile(models.Model):
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='profiles')
    name=models.CharField(max_length=255)
    age_limit=models.CharField(max_length=5,choices=AGE_CHOICES)
    uuid=models.UUIDField(default=uuid.uuid4,unique=True)
    def __str__(self):
        return self.name +" "+self.age_limit

class MovieQuerySet(models.QuerySet):
    def for_profile(self, profile):
        """Catálogo visible para un perfil.

        Los perfiles Kids solo ven contenido Kids. Los perfiles All ven el
        contenido All y también el que no tiene clasificación (age_limit vacío).
        """
        if profile.age_limit == 'Kids':
            return self.filter(age_limit='Kids')
        return self.filter(models.Q(age_limit='All') | models.Q(age_limit__isnull=True) | models.Q(age_limit=''))


class Movie(models.Model):
    title=models.CharField(max_length=255)
    description=models.TextField(blank=True,null=True)
    created =models.DateTimeField(auto_now_add=True)
    uuid=models.UUIDField(default=uuid.uuid4,unique=True)
    type=models.CharField(max_length=10,choices=MOVIE_TYPE)
    flyer=models.ImageField(upload_to='flyers',blank=True,null=True)
    age_limit=models.CharField(max_length=5,choices=AGE_CHOICES,blank=True,null=True)

    objects = MovieQuerySet.as_manager()

    def __str__(self):
        return self.title

    def episodes(self):
        """Videos ordenados por su campo `order` (y por id si empatan)."""
        return self.videos.order_by('order', 'id')

class Video(models.Model):
    movie=models.ForeignKey(Movie,on_delete=models.CASCADE,related_name='videos',blank=True,null=True)
    order=models.PositiveIntegerField(default=0,help_text='Posición del episodio (menor primero)')
    title=models.CharField(max_length=255,blank=True,null=True)
    file=models.URLField(max_length=1000,blank=True,null=True,help_text='URL del video (p. ej. de Cloudinary)')

    class Meta:
        ordering=['movie_id','order','id']

    def __str__(self):
        return self.title or f'Video #{self.pk}'
