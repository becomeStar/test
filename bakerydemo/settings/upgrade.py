"""Development and migration rehearsal using copies, never the legacy DB/media."""
import os
from pathlib import Path

from .dev import *  # noqa: F403, F401

UPGRADE_ROOT = Path(BASE_DIR) / 'data' / 'upgrade'
UPGRADE_ROOT.mkdir(parents=True, exist_ok=True)
UPGRADE_DB = Path(os.environ.get('BAKERY_UPGRADE_DB', UPGRADE_ROOT / 'bakerydemodb')).resolve()
if UPGRADE_DB == (Path(BASE_DIR) / 'bakerydemodb').resolve():
    raise RuntimeError('The upgrade settings must not use the original bakerydemodb.')
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': str(UPGRADE_DB)}}
MEDIA_ROOT = str(UPGRADE_ROOT / 'media')
STATIC_ROOT = str(UPGRADE_ROOT / 'static')
