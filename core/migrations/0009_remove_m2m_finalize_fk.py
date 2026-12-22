import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    """Paso 3/3: elimina los ManyToMany y deja las ForeignKey definitivas."""

    dependencies = [
        ('core', '0008_copy_m2m_to_fk'),
    ]

    operations = [
        migrations.RemoveField(model_name='customuser', name='profiles'),
        migrations.RemoveField(model_name='movie', name='videos'),
        migrations.AlterField(
            model_name='profile',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                    related_name='profiles', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='video',
            name='movie',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE,
                                    related_name='videos', to='core.movie'),
        ),
        migrations.AlterModelOptions(
            name='video',
            options={'ordering': ['movie_id', 'order', 'id']},
        ),
        migrations.AlterField(
            model_name='profile',
            name='name',
            field=models.CharField(max_length=255),
        ),
        migrations.AlterField(
            model_name='movie',
            name='title',
            field=models.CharField(max_length=255),
        ),
        migrations.AlterField(
            model_name='video',
            name='title',
            field=models.CharField(blank=True, max_length=255, null=True),
        ),
        migrations.AlterField(
            model_name='video',
            name='file',
            field=models.URLField(blank=True, help_text='URL del video (p. ej. de Cloudinary)',
                                  max_length=1000, null=True),
        ),
    ]
