import os
import dj_database_url
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR=Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR/'.env')

SECRET_KEY=os.getenv('DJANGO_SECRET_KEY','dev-only-change-me')

DEBUG=os.getenv('DJANGO_DEBUG','True').lower() in ('1','true','yes','on')

ALLOWED_HOSTS=os.getenv('DJANGO_ALLOWED_HOSTS','localhost,127.0.0.1').split(',')

INSTALLED_APPS=[
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core'
    ]

MIDDLEWARE=[
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware'
    ]

ROOT_URLCONF='config.urls'

TEMPLATES=[
    {
        'BACKEND':'django.template.backends.django.DjangoTemplates',
        'DIRS':[],
        'APP_DIRS':True,
        'OPTIONS':{
            'context_processors':[
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages'
                ]
            }
        }
    ]

WSGI_APPLICATION='config.wsgi.application'

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(DATABASE_URL)
    }
else:
    DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "university_lms"),
        "USER": os.getenv("DB_USER", "postgres"),
        "PASSWORD": os.getenv("DB_PASSWORD", "postgres"),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}


FAISS_INDEX_DIR = Path(os.getenv("FAISS_INDEX_DIR", BASE_DIR / "faiss_indexes"))

OLLAMA_BASE_URL = os.getenv(
    'OLLAMA_BASE_URL',
    'http://localhost:11434'
).rstrip('/')

OLLAMA_EMBEDDING_MODEL = os.getenv('OLLAMA_EMBEDDING_MODEL')
OLLAMA_TIMEOUT = float(os.getenv('OLLAMA_TIMEOUT', '120'))

AUTH_USER_MODEL='core.User'

AUTH_PASSWORD_VALIDATORS=[
    {'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator'}
]

LANGUAGE_CODE='en-us';
TIME_ZONE='Asia/Karachi';
USE_I18N=True;
USE_TZ=True

STATIC_URL='static/';
STATIC_ROOT=BASE_DIR/'staticfiles';
MEDIA_URL='media/';
MEDIA_ROOT=BASE_DIR/'media';
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'

CORS_ALLOWED_ORIGINS=os.getenv('CORS_ALLOWED_ORIGINS','http://localhost:5173').split(',')

REST_FRAMEWORK={
    'DEFAULT_AUTHENTICATION_CLASSES':('rest_framework_simplejwt.authentication.JWTAuthentication',),'DEFAULT_PERMISSION_CLASSES':('rest_framework.permissions.IsAuthenticated',)
    }

SIMPLE_JWT={
    'ACCESS_TOKEN_LIFETIME':timedelta(minutes=45),
    'REFRESH_TOKEN_LIFETIME':timedelta(days=7)
    }

# LLM provider configuration: each agent can be switched independently via .env.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
SUPERVISOR_LLM_PROVIDER = os.getenv('SUPERVISOR_LLM_PROVIDER').lower()
SUPERVISOR_LLM_MODEL = os.getenv('SUPERVISOR_LLM_MODEL')
VALIDATION_LLM_PROVIDER = os.getenv('VALIDATION_LLM_PROVIDER').lower()
VALIDATION_LLM_MODEL = os.getenv('VALIDATION_LLM_MODEL')

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'loggers': {'unimind.agents': {'handlers': ['console'], 'level': 'INFO', 'propagate': False}, 'unimind.publish': {'handlers': ['console'], 'level': 'INFO', 'propagate': False}},
}

LLM_REQUEST_TIMEOUT = float(os.getenv('LLM_REQUEST_TIMEOUT', '90'))
TEACHER_REGISTRATION_KEY = os.getenv('teacher_key', '')

DRIVE_TOKEN_ENCRYPTION_KEY = os.getenv('DRIVE_TOKEN_ENCRYPTION_KEY', '')
