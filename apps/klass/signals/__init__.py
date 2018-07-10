import django.dispatch

class_created = django.dispatch.Signal(providing_args=["klass"])
student_info_updated = django.dispatch.Signal(providing_args=["student"])
