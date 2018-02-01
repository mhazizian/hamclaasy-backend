from django.db import models
from django.utils.crypto import get_random_string

from apps.badge.models import Badge
from apps.file.models import File
from utils import exc


class ClassManager(models.Manager):
    use_in_migrations = False

    def _create_class(self, school_name, title, owner, gender, inv_code, image, description=None, **extra_fields):
        if (not title) and (not school_name):
            raise exc.CreateClassNoDataException

        klass = self.model(
            school_name=school_name,
            title=title,
            gender=gender,
            owner=owner,
            invite_code=inv_code,
            image=image,
            description=description,
            **extra_fields,
        )
        klass.save(using=self._db)
        Badge.init_klass(klass)
        return klass

    def create(self, owner, gender, image_uuid, description=None, school_name=None, title=None, **extra_fields):
        inv_code = self.generate_invite_code()

        try:
            image = File.objects.get(uuid=image_uuid)
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        return self._create_class(school_name, title, owner, gender, inv_code, image, description, **extra_fields)

    def generate_invite_code(self):
        invite_code = self._gen_inv_code()

        while self.filter(invite_code=invite_code).exists():
            invite_code = self._gen_inv_code()
        return invite_code

    @classmethod
    def _gen_inv_code(cls):
        return get_random_string(
            length=5,
            allowed_chars='123456789QWERTYUPASDFGHJKLZXCVBNM',
        )
