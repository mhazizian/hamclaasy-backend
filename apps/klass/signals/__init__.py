import django.dispatch

class_created = django.dispatch.Signal(providing_args=["klass"])