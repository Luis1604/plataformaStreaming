<div align="center">

<img src="static/notflix.png" alt="Notflix" width="300">

Plataforma de streaming de video educativa hecha con Django.<br>
<a href="https://github.com/Luis1604/plataformaStreaming">github.com/Luis1604/plataformaStreaming</a>

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Django-5.2_LTS-092E20?logo=django&logoColor=white" alt="Django 5.2 LTS">
  <img src="https://img.shields.io/badge/django--allauth-65-2E7D32" alt="django-allauth 65">
  <img src="https://img.shields.io/badge/Jazzmin-4-DC3545" alt="Jazzmin 4">
  <img src="https://img.shields.io/badge/Tailwind_CSS-2-06B6D4?logo=tailwindcss&logoColor=white" alt="Tailwind CSS 2">
  <img src="https://img.shields.io/badge/HTML5-Templates-E34F26?logo=html5&logoColor=white" alt="HTML5 Templates">
</p>
<p>
  <img src="https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white" alt="SQLite 3">
  <img src="https://img.shields.io/badge/PostgreSQL-prod-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL prod">
  <img src="https://img.shields.io/badge/Cloudinary-media-3448C5?logo=cloudinary&logoColor=white" alt="Cloudinary media">
  <img src="https://img.shields.io/badge/Gunicorn-27-499848?logo=gunicorn&logoColor=white" alt="Gunicorn 27">
  <img src="https://img.shields.io/badge/WhiteNoise-6-555555" alt="WhiteNoise 6">
  <img src="https://img.shields.io/badge/Render-deploy-46E3B7?logo=render&logoColor=white" alt="Render deploy">
</p>

</div>

---

Plataforma de streaming de video desarrollada con Django. Proyecto ideal para estudiantes universitarios que desean aprender desarrollo web full-stack con Python.

## Objetivo Educativo

Este proyecto está diseñado como recurso de aprendizaje para:

- **Desarrollo Backend**: Django, ORM, autenticación, middlewares
- **Bases de Datos**: SQLite (desarrollo), PostgreSQL (producción)
- **Almacenamiento en la Nube**: Integración con Cloudinary
- **Frontend**: Django Templates, Tailwind CSS
- **Despliegue**: Configuración para Render
- **Buenas Prácticas**: Variables de entorno, testing, Git

## Características

- Autenticación de usuarios con email
- Múltiples perfiles por cuenta (hasta 5)
- Filtrado de contenido por edad (Todo público / Niños)
- Reproductor de video integrado
- Panel de administración para gestión de contenido
- Almacenamiento de medios en Cloudinary
- Tests automatizados (35 tests)

## Tecnologías

| Componente | Tecnología |
|------------|------------|
| Lenguaje | <img src="https://cdn.simpleicons.org/python" width="16"> Python 3.10+ |
| Backend | <img src="https://cdn.simpleicons.org/django/092E20" width="16"> Django 5.2 LTS |
| Base de datos (dev) | <img src="https://cdn.simpleicons.org/sqlite" width="16"> SQLite |
| Base de datos (prod) | <img src="https://cdn.simpleicons.org/postgresql" width="16"> PostgreSQL |
| Autenticación | django-allauth |
| Panel de administración | Django Admin + Jazzmin 4 |
| Almacenamiento de medios | <img src="https://cdn.simpleicons.org/cloudinary" width="16"> Cloudinary |
| Frontend | <img src="https://cdn.simpleicons.org/tailwindcss" width="16"> Django Templates + Tailwind CSS |
| Servidor | <img src="https://cdn.simpleicons.org/gunicorn" width="16"> Gunicorn + WhiteNoise |
| Despliegue | <img src="https://cdn.simpleicons.org/render" width="16"> Render |

## Requisitos

- Python 3.10+ (recomendado 3.12 o superior; probado con 3.14)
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
3. En la tabla **Videos** de la misma página, agregar los episodios (ver abajo)
4. Guardar la película

### Agregar Videos a una Película

Los videos se agregan directamente desde la página de la película (tabla **Videos** al final del formulario), o desde **Core > Videos > Add Video**:

- **Movie**: Película o serie a la que pertenece
- **Order**: Posición del episodio (los menores van primero)
- **Title**: Nombre del video/episodio
- **File**: URL del video (por ejemplo, la URL de Cloudinary). Si no se indica el esquema, se asume `https://`

**Nota para Series**: Para series (`seasonal`), agregar múltiples videos a la misma película y numerarlos con **Order**. Cada video pertenece a una sola película; al borrar la película se borran sus videos.

### Gestionar Usuarios

En **Core > Custom users** puedes:

- Ver todos los usuarios registrados
- Asignar permisos de staff/admin
- Ver y editar los perfiles de cada usuario (tabla al final del formulario)

### Gestionar Perfiles

En **Core > Profiles** puedes:

- Ver todos los perfiles creados y su usuario dueño
- Modificar el tipo de perfil (Adulto/Niños)
- Eliminar perfiles (cada perfil pertenece a un solo usuario; al borrar el usuario se borran sus perfiles)

### Ejemplo: Agregar una Serie con Episodios

```
1. Crear Movie:
   - Title: "Mi Serie"
   - Type: seasonal
   - Age limit: All

2. Crear Video (Episodio 1):
   - Movie: Mi Serie
   - Order: 1
   - Title: "Piloto"
   - File: https://res.cloudinary.com/<tu-cloud>/video/upload/episodio1.mp4

3. Crear Video (Episodio 2):
   - Movie: Mi Serie
   - Order: 2
   - Title: "El Comienzo"
   - File: https://res.cloudinary.com/<tu-cloud>/video/upload/episodio2.mp4
```

Los episodios aparecerán en la página de detalle de la serie, en el orden indicado por **Order**.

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
│   ├── tests.py        # Tests automatizados (35 tests)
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
4. Crear una base de datos PostgreSQL en Render y definir `DATABASE_URL` (Render la entrega con la conexión completa; tiene prioridad sobre `DB_*`)
5. El archivo `build.sh` se ejecutará automáticamente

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
