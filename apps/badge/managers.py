from django.db import models
from apps.file.models import File
from utils import exc


class BadgeManager(models.Manager):
    use_in_migrations = False

    def _create_badge(self, title, creator, klass, image, **extra_fields):
        badge = self.model(
            title=title,
            creator=creator,
            klass=klass,
            image=image,
            **extra_fields,
        )
        badge.save(using=self._db)
        return badge

    def create(self, title, creator, klass, image_uuid, **extra_fields):
        try:
            image = File.objects.get(uuid=image_uuid)
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        return self._create_badge(title, creator, klass, image, **extra_fields)
