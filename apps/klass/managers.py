from django.db import models
from apps.badge.models import Badge
from apps.file.models import File
from apps.user.models import User
from utils import exc


class ClassManager(models.Manager):
    use_in_migrations = False

    def _create_class(self, school_name, title, owner, gender, image, description=None, **extra_fields):
        if (not title) and (not school_name):
            raise exc.CreateClassNoDataException

        klass = self.model(
            school_name=school_name,
            title=title,
            gender=gender,
            owner=owner,
            image=image,
            description=description,
            **extra_fields,
        )
        klass.save(using=self._db)
        Badge.init_klass(klass)
        return klass

    def create(self, owner, gender, image_uuid, description=None, school_name=None, title=None, **extra_fields):
        try:
            image = File.objects.get(uuid=image_uuid)
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        return self._create_class(school_name, title, owner, gender, image, description, **extra_fields)
