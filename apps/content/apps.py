from django.apps import AppConfig


class ClassConfig(AppConfig):
    name = 'apps.content'


    def ready(self):
        import apps.content.signals.handlers

