import django.dispatch

new_teacher = django.dispatch.Signal(providing_args=["user", ])
