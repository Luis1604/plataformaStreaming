# Notflix - Plataforma de Streaming

Plataforma de streaming de video desarrollada con Django. Proyecto ideal para estudiantes universitarios que desean aprender desarrollo web full-stack con Python.

## Objetivo Educativo

Este proyecto está diseñado como recurso de aprendizaje para:

- **Desarrollo Backend**: Django, ORM, autenticación, middlewares
- **Bases de Datos**: SQLite (desarrollo), PostgreSQL (producción)
- **Almacenamiento en la Nube**: Integración con Cloudinary
- **Frontend**: Django Templates, Tailwind CSS
- **Despliegue**: Configuración para Render/Heroku
- **Buenas Prácticas**: Variables de entorno, testing, Git

## Características

- Autenticación de usuarios con email
- Múltiples perfiles por cuenta (hasta 5)
- Filtrado de contenido por edad (Todo público / Niños)
- Reproductor de video integrado
- Panel de administración para gestión de contenido
- Almacenamiento de medios en Cloudinary
- Tests automatizados (23 tests)

## Tecnologías

| Componente | Tecnología |
|------------|------------|
| Backend | Django 4.2 |
| Base de datos (dev) | SQLite |
| Base de datos (prod) | PostgreSQL |
| Autenticación | django-allauth |
| Almacenamiento de medios | Cloudinary |
| Frontend | Django Templates + Tailwind CSS |
| Servidor | Gunicorn + WhiteNoise |

## Requisitos

- Python 3.10+ (recomendado 3.12)
- Cuenta de Cloudinary (gratuita)
- PostgreSQL (opcional, solo para producción)

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/Luis1604/plataformaStreaming.git
cd plataformaStreaming
```

### 2. Crear y activar entorno virtual

```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copiar el archivo de ejemplo y configurar:

```bash
cp .env.example .env
```

Editar `.env` con tus credenciales:

```env
SECRET_KEY=tu-clave-secreta-aqui
DEBUG=True
USE_SQLITE=True
CLOUDINARY_CLOUD_NAME=tu-cloud-name
CLOUDINARY_API_KEY=tu-api-key
CLOUDINARY_API_SECRET=tu-api-secret
```

### 5. Base de Datos

#### Opción A: SQLite (Recomendado para desarrollo/aprendizaje)

Configurar en `.env`:

```env
USE_SQLITE=True
```

Luego ejecutar migraciones:

```bash
python manage.py migrate
```

#### Opción B: PostgreSQL (Para producción)

Configurar en `.env`:

```env
USE_SQLITE=False
DB_NAME=nombre_base_datos
DB_USER=usuario
DB_PASSWORD=contraseña
DB_HOST=localhost
DB_PORT=5432
```

### 6. Crear superusuario

```bash
python manage.py createsuperuser
```

### 7. Ejecutar servidor

```bash
python manage.py runserver
```

Acceder a `http://localhost:8000`

## Uso

1. Registrarse o iniciar sesión
2. Crear un perfil (máximo 5 por cuenta)
3. Navegar y reproducir contenido

## Panel de Administración

El panel de administración de Django permite gestionar todo el contenido de la plataforma. Acceder a `http://localhost:8000/admin` con las credenciales del superusuario.

### Agregar una Película

1. En el panel de admin, ir a **Core > Movies > Add Movie**
2. Completar los campos:
   - **Title**: Nombre de la película
   - **Description**: Sinopsis o descripción
   - **Flyer**: Imagen de portada (se sube a Cloudinary)
   - **Type**: Seleccionar tipo
     - `single` - Película (un solo video)
     - `seasonal` - Serie (múltiples episodios)
   - **Age limit**: Clasificación por edad
     - `All` - Todo público
     - `Kids` - Solo para perfiles de niños
3. Guardar la película

### Agregar Videos a una Película

1. Ir a **Core > Videos > Add Video**
2. Completar:
   - **Title**: Nombre del video/episodio
   - **Movie**: Seleccionar la película a la que pertenece
   - **File**: Subir el archivo de video (se almacena en Cloudinary)
3. Guardar el video

**Nota para Series**: Para series (`seasonal`), agregar múltiples videos asociados a la misma película. Cada video será un episodio numerado automáticamente.

### Gestionar Usuarios

En **Core > Custom users** puedes:

- Ver todos los usuarios registrados
- Verificar emails de usuarios
- Asignar permisos de staff/admin
- Ver perfiles asociados a cada usuario

### Gestionar Perfiles

En **Core > Profiles** puedes:

- Ver todos los perfiles creados
- Modificar el tipo de perfil (Adulto/Niños)
- Eliminar perfiles

### Ejemplo: Agregar una Serie con Episodios

```
1. Crear Movie:
   - Title: "Mi Serie"
   - Type: seasonal
   - Age limit: All

2. Crear Video (Episodio 1):
   - Title: "Piloto"
   - Movie: Mi Serie
   - File: episodio1.mp4

3. Crear Video (Episodio 2):
   - Title: "El Comienzo"
   - Movie: Mi Serie
   - File: episodio2.mp4
```

Los episodios aparecerán automáticamente en la página de detalle de la serie.

### Configuración de Cloudinary

Para que las imágenes y videos funcionen correctamente:

1. Crear cuenta gratuita en [Cloudinary](https://cloudinary.com)
2. Obtener credenciales del Dashboard
3. Configurar en `.env`:

```env
CLOUDINARY_CLOUD_NAME=tu-cloud-name
CLOUDINARY_API_KEY=tu-api-key
CLOUDINARY_API_SECRET=tu-api-secret
```

**Límites gratuitos de Cloudinary**:
- 25 GB de almacenamiento
- 25 GB de ancho de banda mensual
- Transformaciones de imagen incluidas

## Testing

Ejecutar todos los tests:

```bash
python manage.py test
```

Tests con detalle:

```bash
python manage.py test -v 2
```

Test específico:

```bash
python manage.py test core.tests.ProfileModelTest
```

## Estructura del Proyecto

```
├── notflix_project/    # Configuración del proyecto Django
│   ├── settings.py     # Configuración principal
│   ├── urls.py         # Rutas principales
│   ├── wsgi.py         # Entrada WSGI
│   └── asgi.py         # Entrada ASGI
├── core/               # Aplicación principal
│   ├── models.py       # Modelos: CustomUser, Profile, Movie, Video
│   ├── views.py        # Vistas de la aplicación
│   ├── tests.py        # Tests automatizados (23 tests)
│   └── urls.py         # Rutas de la aplicación
├── templates/          # Plantillas HTML
│   ├── base.html       # Template base
│   ├── errors/         # Páginas 404 y 500
│   └── account/        # Login y registro
├── static/             # Archivos estáticos (CSS, imágenes)
├── venv/               # Entorno virtual (no incluido en git)
└── .env                # Variables de entorno (no incluido en git)
```

## Despliegue en Render

1. Crear cuenta en [Render](https://render.com)
2. Conectar repositorio de GitHub
3. Configurar variables de entorno en el dashboard
4. El archivo `build.sh` se ejecutará automáticamente

```bash
./build.sh
```

## Recursos de Aprendizaje

- [Documentación de Django](https://docs.djangoproject.com/)
- [django-allauth](https://django-allauth.readthedocs.io/)
- [Cloudinary con Django](https://cloudinary.com/documentation/django_integration)
- [Tailwind CSS](https://tailwindcss.com/docs)

## Contribuir

Este es un proyecto educativo. Las contribuciones son bienvenidas:

1. Fork del repositorio
2. Crear rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## Licencia

Proyecto de uso educativo. Libre para usar, modificar y distribuir con fines de aprendizaje.

---

Desarrollado como proyecto universitario para aprender desarrollo web con Django.
