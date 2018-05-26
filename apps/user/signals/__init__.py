import django.dispatch

new_user = django.dispatch.Signal(providing_args=["user", "is_created"])
