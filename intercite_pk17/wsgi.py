import os, sys

# Chemin vers ton projet
path = '/home/Intercitepk17/Intercitepk17'
if path not in sys.path:
    sys.path.append(path)

# Paramètre Django
os.environ['DJANGO_SETTINGS_MODULE'] = 'intercite_pk17.settings'

# Application WSGI
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
