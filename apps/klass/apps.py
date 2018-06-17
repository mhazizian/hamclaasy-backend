from django.apps import AppConfig


class ClassConfig(AppConfig):
    name = 'apps.klass'

    def ready(self):
        import apps.klass.signals.handlers