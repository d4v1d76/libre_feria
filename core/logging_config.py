# =============================================================================
# LIBRE_FERIA - Configuración de Logging
# =============================================================================

from pathlib import Path

# BASE_DIR se pasa desde settings.py
BASE_DIR = Path(__file__).resolve().parent.parent

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
        'django.server': {
            '()': 'django.utils.log.ServerFormatter',
            'format': '[{server_time}] {message}',
            'style': '{',
        },
    },
    'filters': {
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'debug.log',
            'formatter': 'verbose',
        },
        'errors': {
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'errors.log',
            'formatter': 'verbose',
            'level': 'ERROR',
        },
        'django.server': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'django.server',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file', 'errors'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.request': {
            'handlers': ['errors'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.server': {
            'handlers': ['django.server'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console', 'file', 'errors'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps.usuarios': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
        'apps.catalogo': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
        'apps.carrito': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
        'apps.pedidos': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
    },
}
