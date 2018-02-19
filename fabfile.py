from fabric.api import env, run, cd, local

host = 'backend@195.201.13.227'
env.hosts = [host]
env.project_root = '/home/backend/www/hamclaasy-backend'


def pull(*args):
    with cd(env.project_root):
        run('git pull origin master')


def reset():
    run('touch {}/reload'.format(env.project_root))
    run('sudo /etc/init.d/hamclassy-worker restart')


def pull_in_server():
    pull()
    reset()


def deploy():
    local("git push origin master")
    pull_in_server()


def test():
    env.user = 'hamclassy'
    env.hosts = ['hamclassy@82.102.12.207']
    env.project_root = '/home/hamclassy/www/hamclaasy-backend'
