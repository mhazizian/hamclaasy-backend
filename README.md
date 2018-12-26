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
1- install RabbitMQ : https://www.digitalocean.com/community/tutorials/how-to-install-and-manage-rabbitmq
2- install redis : for ubuntu 16.04 : https://askubuntu.com/questions/868848/how-to-install-redis-on-ubuntu-16-04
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


## ELK
#### Doc:
using ELK with docker:  
http://elk-docker.readthedocs.io

customizing index-pattern mapping in elastic:  
https://www.elastic.co/guide/en/elasticsearch/reference/current/indices-put-mapping.html

for apm-server we used elastic apm-server client for django:  
https://www.elastic.co/guide/en/apm/agent/python/current/django-support.html

System-Metrics Doc:  
https://www.elastic.co/guide/en/beats/metricbeat/6.x/metricbeat-getting-started.html

FileBeat installation Doc:  
https://www.elastic.co/guide/en/beats/filebeat/6.x/filebeat-installation.html

we used external volume to store logged data for Persisting log data  
Volume name: elk-data

##### Delete old logs:
to delete logs older than 45 days, use scripts/remove_old_logs_from_logstash.sh script  
related document for curator:
- doc: https://www.elastic.co/guide/en/elasticsearch/client/curator/5.6/index.html
- sample config file:https: //www.elastic.co/guide/en/elasticsearch/client/curator/current/configfile.html
- delete indoces: https://www.elastic.co/guide/en/elasticsearch/client/curator/5.6/delete_indices.html

#### Initializing ELK:
```bash
$ sudo ./elk-DockerConfig/init_container.sh


#### File-Beat ####
$ sudo dpkg -i filebeat-6.4.0-amd64.deb
$ sudo vim /etc/filebeat/filebeat.yml
# ensure that service is enabled and is connected to Kibana and Elasticsearch
$ sudo filebeat modules enable nginx
$ sudo filebeat setup
$ sudo service filebeat start


#### APM-Server ####
$ sudo dpkg -i apm-server-6.4.0-amd64.deb
$ sudo apm-server setup
$ sudo systemctl start apm-server.service
# check whether it's working or not:
$ python manage.py elasticapm check
$ python manage.py elasticapm test


#### Metric-Beat ####
$ sudo dpkg -i metricbeat-6.4.0-amd64.deb
$ sudo vim /etc/metricbeat/metricbeat.yml
# ensure that service is enabled and is connected to Kibana and Elasticsearch
$ sudo metricbeat modules enable system
# in case of not founding system module, change metricbeat.config.modules.path in settings.
$ sudo metricbeat setup
$ sudo service metricbeat start
```


for starting service: (assumption: ELK is already configured.)
```bash
$ sudo docker start elk
$ sudo systemctl start apm-server.service
$ sudo service filebeat start
$ sudo service metricbeat start

# test/check apm-server:
$ python manage.py elasticapm check
$ python manage.py elasticapm test
```
for disabling apm-server in production server, set DEBUG=True in ELASTIC_APM settings

#### ELK Security:  
```
1- run docker with local ip address:  `‍‍‍‍‍‍‍‍‍‍‍‍‍d‍‍‍ocker run -p 127.0.0.1:5601:5601 -p 127.0.0.1:9200:9200 -p 127.0.0.1:5044:5044 -d --name elk sebp/elk`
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