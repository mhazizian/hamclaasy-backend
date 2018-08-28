# HamClassy Backend
backend.hamclassy.ir


## Technologies
```
- Django: web application
- Celery: asynchronous task queue
- Redis: celery result backend
- RabbitMQ: celery broker
- PostgreSQL: file info and file storage database
- Django CKEditor: rich text editor for django admin panel
- Django-Simple-Captcha: captcha form validation for django
- Sentry SDK for django: realtime error Monitoring
- ELK : server logging
```

## Install os requirements
based on Ubuntu operation-system:  
project main requirements:
```bash
$ sudo apt-get install python3.6
$ sudo apt-get install imagemagick
$ sudo apt-get install exiftool
```
for PostgresQL
```bash
$ sudo apt-get install postgresql
```
for django-simple-captcha:
```bash
$ sudo apt-get install libz
$ sudo apt-get install libjpeg
$ sudo apt-get install libfreetype6
```

## Install python requirements
```bash
$ pip install -r requirements.txt
```

## Update Database Data
```bash
$ python manage.py update_data 
```

## Starting celery worker process in development mode
```bash
$ celery -A hamclassy worker -l info
```

## Instructions of celery setup and running celery in production mode
Document: http://docs.celeryproject.org/en/latest/userguide/daemonizing.html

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

## Run sudo command with no password
Document:  
https://askubuntu.com/a/443071/398553


## ELK Document
http://elk-docker.readthedocs.io

for apm-server we used elastic apm-server client for django:  
https://www.elastic.co/guide/en/apm/agent/python/2.x/django-support.html

System metrics Doc:  
https://www.elastic.co/guide/en/beats/metricbeat/6.x/metricbeat-getting-started.html

```bash
$ sudo docker start elk
$ sudo /etc/init.d/filebeat start

# starting apm-server:
$ sudo systemctl start apm-server.service
# test/check apm-server:
$ python manage.py elasticapm check
$ python manage.py elasticapm test

# starting System Metrics:
# settings: /etc/metricbeat/metricbeat.yml
# Enable and configure the system module:
$ sudo metricbeat modules enable system
# Start Metricbeat:
$ sudo metricbeat setup
$ sudo service metricbeat start
```
for disabling apm-server in production server, set DEBUG=True in ELASTIC_APM settings

###### for ELK Security:  
```
1- run docker with local ip address:  `‍‍‍‍‍‍‍‍‍‍‍‍‍d‍‍‍ocker run -p 127.0.0.1:5601:5601 -p 127.0.0.1:9200:9200 -p 127.0.0.1:5044:5044 -it --name elk sebp/elk`
2- use the nginx reverse proxy to access your Kibana dashboard.
3- set appropriate sub-domain to access Kibana dashboard.
```

## Django Sentry Document
Doc:    
https://docs.sentry.io/clients/python/integrations/django/

project url:  
https://sentry.io/hamclassy/django-hamclassy/

```bash
# test sentry
$ python manage.py raven test
```

###### Captcha
for captcha we used django-simple-captcha:  
https://github.com/mbi/django-simple-captcha

###### Django CKEditor Document
https://github.com/django-ckeditor/django-ckeditor