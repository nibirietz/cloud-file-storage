from split_settings.tools import include

_base_settings = [
    'components/common.py',
    'components/caches.py',
]

include(*_base_settings)
