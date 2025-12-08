

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-^uribg_)ay^)_-k4#%4r%w8)_b1%xdipq3#j28vq-o5rf!4@me'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = [
    'admin_interface',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'store',
    'colorfield',
    'tailwind',
    'theme',
    'channels'


]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'myshop.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'store.context_processors.categories_processor',
            ],
        },
    },
]

WSGI_APPLICATION = 'myshop.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/


# مسیر دایرکتوری استاتیک پروژه
STATICFILES_DIRS = [
    BASE_DIR / "static",  # مسیر استاتیک پیش‌فرض
    BASE_DIR / "theme/static", # این باید به دایرکتوری static شما اشاره کند
]

# دایرکتوری برای فایل‌های استاتیک در محیط تولید
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# مسیر URL برای فایل‌های استاتیک
STATIC_URL = '/static/'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'



TAILWIND_APP_NAME = 'theme'

NPM_BIN_PATH = "C:/Program Files/nodejs/npm.cmd"


NOWPAYMENTS_API_KEY = '7HHWV2G-BGA401R-PSR7HG5-AED26Z3'

AUTH_USER_MODEL = 'store.CustomUser'
ASGI_APPLICATION = 'myshop.asgi.application'


#STATIC_URL = '/static/'
#STATICFILES_DIRS = [
#    BASE_DIR / 'static',  # مسیر فایل‌های استاتیک اصلی
#]
# = BASE_DIR / 'staticfiles'  # مسیر نهایی برای فایل‌های استاتیک در محیط تولید




MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# settings.py

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # استفاده از سرور SMTP گوگل (در صورت استفاده از Gmail)
EMAIL_PORT = 587  # پورت برای اتصال به سرور SMTP
EMAIL_USE_TLS = True  # استفاده از TLS برای ارتباط امن
EMAIL_HOST_USER = 'your-email@gmail.com'  # ایمیل شما برای ارسال ایمیل
EMAIL_HOST_PASSWORD = 'your-email-password'  # پسورد ایمیل شما (برای امنیت بیشتر می‌توانید از Google App Password استفاده کنید)
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER  # ایمیل فرستنده به طور پیش‌فرض



LOGIN_REDIRECT_URL = 'home'


SITE_URL = 'http://127.0.0.1:8000'



# این تنظیمات برای استفاده از django-admin-interface هست
X_FRAME_OPTIONS = 'SAMEORIGIN'
ADMIN_INTERFACE_THEME = 'default'  # می‌تونی رنگ‌ها و تم‌ها رو اینجا تغییر بدی

