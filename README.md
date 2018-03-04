# HamClassy Backend
backend.hamclassy.ir


## Technologies
```
- Django: web application
- Celery: asynchronous task queue
- Redis: celery result backend
- RabbitMQ: celery broker
- PostgreSQL: file info and file storage database
```

Install os requirements
=======================
```bash
$ sudo apt-get install imagemagick
$ sudo apt-get install exiftool
```

Install python requirements
===========================
```bash
$ pip install -r requirements.txt
```

Update Database Data
====================
```bash
$ python manage.py update_data 
```

Starting celery worker process in development mode
==================================================
```bash
$ celery -A hamclassy worker -l info
```

Instructions of celery setup and running celery in production mode
==================================================================
# http://docs.celeryproject.org/en/latest/userguide/daemonizing.html
```
1- install RabbitMQ
2- install redis
3- put `celery.service` file into `/etc/systemd/system/`
4- put  `celery` file into `/etc/conf.d/`
5- run `mkdir /var/run/celery`
6- run `mkdir /var/log/celery`
7- run `systemctl daemon-reload`
8- run `systemctl {start|stop|restart|status} celery.service`
```

Run sudo command with no password
=================================
# https://askubuntu.com/a/443071/398553
