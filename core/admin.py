from django.contrib import admin
from django.utils.html import format_html
from .models import CustomUser, Profile, Movie, Video


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    """Admin para gestionar usuarios"""
    list_display = ('email', 'is_active', 'is_staff', 'date_joined', 'profile_count')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('email', 'username')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'last_login')
    filter_horizontal = ('profiles', 'groups', 'user_permissions')

    fieldsets = (
        ('Información de Usuario', {
            'fields': ('email', 'username', 'password')
        }),
        ('Perfiles', {
            'fields': ('profiles',),
            'description': 'Perfiles asociados a este usuario (máximo 5)'
        }),
        ('Permisos', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('date_joined', 'last_login'),
            'classes': ('collapse',)
        }),
    )

    def profile_count(self, obj):
        count = obj.profiles.count()
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}/5</span>',
            '#28a745' if count < 5 else '#dc3545',
            count
        )
    profile_count.short_description = 'Perfiles'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Admin para gestionar perfiles"""
    list_display = ('name', 'age_limit_badge', 'uuid_short', 'users_count')
    list_filter = ('age_limit',)
    search_fields = ('name',)
    ordering = ('name',)

    def age_limit_badge(self, obj):
        if obj.age_limit == 'Kids':
            return format_html(
                '<span style="background: #f5c518; color: #000; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">KIDS</span>'
            )
        return format_html(
            '<span style="background: #5b9bd5; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">ALL</span>'
        )
    age_limit_badge.short_description = 'Clasificación'

    def uuid_short(self, obj):
        return str(obj.uuid)[:8] + '...'
    uuid_short.short_description = 'UUID'

    def users_count(self, obj):
        count = obj.customuser_set.count()
        if count == 0:
            return format_html('<span style="color: #999;">Sin usuario</span>')
        return format_html('<span style="color: #28a745;">{} usuario{}</span>', count, 's' if count > 1 else '')
    users_count.short_description = 'Usuarios'


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    """Admin para gestionar películas y series"""
    list_display = ('title', 'flyer_preview', 'type_badge', 'age_limit_badge', 'video_count', 'created')
    list_filter = ('type', 'age_limit', 'created')
    search_fields = ('title', 'description')
    ordering = ('-created',)
    filter_horizontal = ('videos',)
    date_hierarchy = 'created'

    fieldsets = (
        ('Información Principal', {
            'fields': ('title', 'description', 'flyer'),
            'description': 'Datos básicos de la película o serie'
        }),
        ('Configuración', {
            'fields': ('type', 'age_limit'),
            'description': 'Tipo: single (película) o seasonal (serie con episodios)'
        }),
        ('Videos', {
            'fields': ('videos',),
            'description': 'Selecciona los videos asociados a esta película/serie'
        }),
    )

    def flyer_preview(self, obj):
        if obj.flyer and obj.flyer.name:
            return format_html(
                '<img src="{}" style="width: 50px; height: 75px; object-fit: cover; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.3);" />',
                obj.flyer.url
            )
        return format_html(
            '<div style="width: 50px; height: 75px; background: linear-gradient(135deg, #333, #1a1a1a); border-radius: 4px; display: flex; align-items: center; justify-content: center; color: #666; font-size: 9px; text-align: center;">Sin<br>imagen</div>'
        )
    flyer_preview.short_description = 'Portada'

    def type_badge(self, obj):
        if obj.type == 'seasonal':
            return format_html(
                '<span style="background: #9b59b6; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">SERIE</span>'
            )
        return format_html(
            '<span style="background: #3498db; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">PELÍCULA</span>'
        )
    type_badge.short_description = 'Tipo'

    def age_limit_badge(self, obj):
        if obj.age_limit == 'Kids':
            return format_html(
                '<span style="background: #f5c518; color: #000; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">KIDS</span>'
            )
        return format_html(
            '<span style="background: #27ae60; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">TODO PÚBLICO</span>'
        )
    age_limit_badge.short_description = 'Clasificación'

    def video_count(self, obj):
        count = obj.videos.count()
        if count == 0:
            return format_html('<span style="color: #dc3545; font-weight: bold;">0 videos</span>')
        return format_html('<span style="color: #28a745; font-weight: bold;">{} video{}</span>', count, 's' if count > 1 else '')
    video_count.short_description = 'Videos'


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    """Admin para gestionar videos individuales"""
    list_display = ('title', 'has_file', 'file_preview', 'used_in_movies')
    list_filter = ('movie__type', 'movie__age_limit')
    search_fields = ('title',)
    ordering = ('title',)

    fieldsets = (
        ('Información del Video', {
            'fields': ('title', 'file'),
            'description': 'El campo "file" debe contener la URL del video (ej: URL de Cloudinary)'
        }),
    )

    def has_file(self, obj):
        if obj.file:
            return format_html('<span style="color: #28a745; font-weight: bold;">Sí</span>')
        return format_html('<span style="color: #dc3545; font-weight: bold;">No</span>')
    has_file.short_description = 'Tiene archivo'

    def file_preview(self, obj):
        if obj.file:
            short_url = obj.file[:40] + '...' if len(obj.file) > 40 else obj.file
            return format_html(
                '<a href="{}" target="_blank" style="color: #3498db; text-decoration: none;">{}</a>',
                obj.file,
                short_url
            )
        return format_html('<span style="color: #999;">-</span>')
    file_preview.short_description = 'URL del archivo'

    def used_in_movies(self, obj):
        movies = obj.movie_set.all()
        if not movies:
            return format_html('<span style="color: #999;">Sin asignar</span>')
        links = []
        for movie in movies[:3]:
            links.append(format_html(
                '<a href="/admin/core/movie/{}/change/" style="color: #3498db;">{}</a>',
                movie.pk,
                movie.title[:20]
            ))
        result = ', '.join([str(link) for link in links])
        if movies.count() > 3:
            result += f' (+{movies.count() - 3} más)'
        return format_html(result)
    used_in_movies.short_description = 'Usado en'


# Customize admin site headers
admin.site.site_header = "Notflix Admin"
admin.site.site_title = "Notflix"
admin.site.index_title = "Panel de Administración"
