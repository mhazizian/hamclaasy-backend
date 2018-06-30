from fabric.api import env, run, cd, local, sudo, prefix
from contextlib import contextmanager as _contextmanager

host = 'backend@195.201.13.227'
env.hosts = [host]
env.project_root = '/home/backend/www/hamclaasy-backend'
env.activate = 'source /home/backend/www/env/bin/activate'


@_contextmanager
def virtualenv():
    with cd(env.project_root):
        with prefix(env.activate):
            yield


def pull(*args):
    with cd(env.project_root):
        run('git pull')


def celery():
    sudo('systemctl restart celery.service')


def reset():
    run('touch {}/reload'.format(env.project_root))


def deploy():
    local("git push")
    pull()
    reset()


def migrate():
    with virtualenv():
        pull()
        run('source /home/backend/.variables && python manage.py migrate')


def test():
    env.user = 'hamclassy'
    env.hosts = ['hamclassy@82.102.12.207']
    env.project_root = '/home/hamclassy/www/hamclaasy-backend'
    env.activate = 'source /home/hamclassy/www/env/bin/activate'
