from django.apps import AppConfig


class ConversationConfig(AppConfig):
    name = 'apps.conversation'

    def ready(self):
        import apps.conversation.signals.handlers
