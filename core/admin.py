from django.contrib import admin
from django.db import models
from django.conf import settings
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import CustomUser, Profile, Movie, Video


class ProfileInline(admin.TabularInline):
    model = Profile
    fields = ('name', 'age_limit', 'uuid')
    readonly_fields = ('uuid',)
    extra = 0
    max_num = getattr(settings, 'MAX_PROFILES_PER_USER', 5)


# Si falta el esquema en la URL del video, asumir https (comportamiento de Django 6)
URL_HTTPS_OVERRIDES = {models.URLField: {'assume_scheme': 'https'}}


class VideoInline(admin.TabularInline):
    """Episodios de la película/serie, ordenados por el campo "order"."""
    model = Video
    fields = ('order', 'title', 'file')
    extra = 1
    ordering = ('order', 'id')
    formfield_overrides = URL_HTTPS_OVERRIDES


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    """Admin para gestionar usuarios"""
    list_display = ('email', 'is_active', 'is_staff', 'date_joined', 'profile_count')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('email', 'username')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'last_login')
    filter_horizontal = ('groups', 'user_permissions')
    inlines = [ProfileInline]

    fieldsets = (
        ('Información de Usuario', {
            'fields': ('email', 'username', 'password')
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
        max_profiles = getattr(settings, 'MAX_PROFILES_PER_USER', 5)
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}/{}</span>',
            '#28a745' if count < max_profiles else '#dc3545',
            count,
            max_profiles
        )
    profile_count.short_description = 'Perfiles'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Admin para gestionar perfiles"""
    list_display = ('name', 'age_limit_badge', 'uuid_short', 'user')
    list_select_related = ('user',)
    autocomplete_fields = ('user',)
    list_filter = ('age_limit',)
    search_fields = ('name', 'user__email')
    ordering = ('name',)

    def age_limit_badge(self, obj):
        if obj.age_limit == 'Kids':
            return mark_safe('<span style="background: #f5c518; color: #000; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">KIDS</span>')
        return mark_safe('<span style="background: #5b9bd5; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">ALL</span>')
    age_limit_badge.short_description = 'Clasificación'

    def uuid_short(self, obj):
        return str(obj.uuid)[:8] + '...'
    uuid_short.short_description = 'UUID'



@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    """Admin para gestionar películas y series"""
    list_display = ('title', 'flyer_preview', 'type_badge', 'age_limit_badge', 'video_count', 'created')
    list_filter = ('type', 'age_limit', 'created')
    search_fields = ('title', 'description')
    ordering = ('-created',)
    date_hierarchy = 'created'
    inlines = [VideoInline]

    fieldsets = (
        ('Información Principal', {
            'fields': ('title', 'description', 'flyer'),
            'description': 'Datos básicos de la película o serie'
        }),
        ('Configuración', {
            'fields': ('type', 'age_limit'),
            'description': 'Tipo: single (película) o seasonal (serie con episodios)'
        }),
    )

    def flyer_preview(self, obj):
        if obj.flyer and obj.flyer.name:
            return format_html(
                '<img src="{}" style="width: 50px; height: 75px; object-fit: cover; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.3);" />',
                obj.flyer.url
            )
        return mark_safe('<div style="width: 50px; height: 75px; background: linear-gradient(135deg, #333, #1a1a1a); border-radius: 4px; display: flex; align-items: center; justify-content: center; color: #666; font-size: 9px; text-align: center;">Sin<br>imagen</div>')
    flyer_preview.short_description = 'Portada'

    def type_badge(self, obj):
        if obj.type == 'seasonal':
            return mark_safe('<span style="background: #9b59b6; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">SERIE</span>')
        return mark_safe('<span style="background: #3498db; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">PELÍCULA</span>')
    type_badge.short_description = 'Tipo'

    def age_limit_badge(self, obj):
        if obj.age_limit == 'Kids':
            return mark_safe('<span style="background: #f5c518; color: #000; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">KIDS</span>')
        return mark_safe('<span style="background: #27ae60; color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">TODO PÚBLICO</span>')
    age_limit_badge.short_description = 'Clasificación'

    def video_count(self, obj):
        count = obj.videos.count()
        if count == 0:
            return mark_safe('<span style="color: #dc3545; font-weight: bold;">0 videos</span>')
        return format_html('<span style="color: #28a745; font-weight: bold;">{} video{}</span>', count, 's' if count > 1 else '')
    video_count.short_description = 'Videos'


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    """Admin para gestionar videos individuales"""
    list_display = ('title', 'movie', 'order', 'has_file', 'file_preview')
    list_filter = ('movie__type', 'movie__age_limit')
    list_select_related = ('movie',)
    search_fields = ('title', 'movie__title')
    autocomplete_fields = ('movie',)
    formfield_overrides = URL_HTTPS_OVERRIDES

    fieldsets = (
        ('Información del Video', {
            'fields': ('movie', 'order', 'title', 'file'),
            'description': 'El campo "file" debe contener la URL del video (ej: URL de Cloudinary)'
        }),
    )

    def has_file(self, obj):
        if obj.file:
            return mark_safe('<span style="color: #28a745; font-weight: bold;">Sí</span>')
        return mark_safe('<span style="color: #dc3545; font-weight: bold;">No</span>')
    has_file.short_description = 'Tiene archivo'

    def file_preview(self, obj):
        if obj.file:
            short_url = obj.file[:40] + '...' if len(obj.file) > 40 else obj.file
            return format_html(
                '<a href="{}" target="_blank" style="color: #3498db; text-decoration: none;">{}</a>',
                obj.file,
                short_url
            )
        return mark_safe('<span style="color: #999;">-</span>')
    file_preview.short_description = 'URL del archivo'



# Customize admin site headers
admin.site.site_header = "Notflix Admin"
admin.site.site_title = "Notflix"
admin.site.index_title = "Panel de Administración"
