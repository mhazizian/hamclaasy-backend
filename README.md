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

