from os import getenv
from urllib.parse import quote

from dotenv import load_dotenv

load_dotenv()
REDIS_PORT = getenv('REDIS_PORT')
REDIS_PASSWORD = quote(getenv('REDIS_PASSWORD', ''), safe='')
REDIS_URL = f'redis://default:{REDIS_PASSWORD}@localhost:6379/0'

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': REDIS_URL,
    },
}

SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
