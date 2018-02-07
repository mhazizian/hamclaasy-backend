from fabric.api import *

host = 'backend@195.201.13.227'
env.hosts = [host]
project_root = '/home/backend/www/hamclaasy-backend'


def pull(*args):
    with cd(project_root):
        run('git pull origin master')


def reset():
    run('touch {}/reload'.format(project_root))


def pull_in_server():
    pull()
    reset()


def deploy():
    local("git push origin master")
    pull_in_server()
