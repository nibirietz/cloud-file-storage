from os import getenv

from dotenv import load_dotenv

load_dotenv()
redis_port = getenv('REDIS_PORT')

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    },
}

SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
