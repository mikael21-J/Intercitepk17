# Deploiement PythonAnywhere

Compte cible :
- `Intercitepk17`

Domaine par defaut configure dans le projet :
- `intercitepk17.pythonanywhere.com`

## 1. Envoyer le projet

Place le projet dans :

```bash
/home/Intercitepk17/10
```

Si tu utilises Git :

```bash
cd /home/Intercitepk17
git clone <ton-repo> 10
cd 10
```

## 2. Creer le virtualenv

```bash
mkvirtualenv --python=/usr/bin/python3.10 intercitepk17-env
workon intercitepk17-env
cd /home/Intercitepk17/10
pip install -r requirements.txt
```

## 3. Variables d'environnement

Ajoute ceci dans `~/.bashrc` :

```bash
export DJANGO_DEBUG=False
export DJANGO_SECRET_KEY="mets-une-cle-secrete-longue-et-unique"
export DJANGO_ALLOWED_HOSTS="intercitepk17.pythonanywhere.com"
export DJANGO_CSRF_TRUSTED_ORIGINS="https://intercitepk17.pythonanywhere.com"
```

Puis recharge :

```bash
source ~/.bashrc
workon intercitepk17-env
```

## 4. Preparer Django

```bash
cd /home/Intercitepk17/10
python manage.py migrate
python manage.py collectstatic --noinput
```

Si besoin :

```bash
python manage.py createsuperuser
```

## 5. Creer la web app

Dans l'onglet `Web` :
- cree une nouvelle web app
- choisis `Manual configuration`
- choisis Python `3.10`

Virtualenv :

```bash
/home/Intercitepk17/.virtualenvs/intercitepk17-env
```

## 6. Fichier WSGI

Dans le fichier WSGI PythonAnywhere, colle :

```python
import os
import sys

project_home = '/home/Intercitepk17/10'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'intercite_pk17.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

## 7. Static et Media

Dans l'onglet `Web`, ajoute :

- URL : `/static/`
- Directory : `/home/Intercitepk17/10/staticfiles`

- URL : `/media/`
- Directory : `/home/Intercitepk17/10/media`

## 8. Reload

Clique sur `Reload`.

## 9. Verification rapide

Teste :

- `/`
- `/dashboard/`
- `/admin-dashboard/`
- `/actu/`

## 10. Si tu passes plus tard a MySQL

Les variables sont deja prevues :

```bash
export DJANGO_DB_ENGINE="django.db.backends.mysql"
export DJANGO_DB_NAME="..."
export DJANGO_DB_USER="..."
export DJANGO_DB_PASSWORD="..."
export DJANGO_DB_HOST="..."
export DJANGO_DB_PORT="3306"
```
