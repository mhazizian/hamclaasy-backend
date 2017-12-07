from django.db import models
from django.utils.crypto import get_random_string


class ClassManager(models.Manager):
    use_in_migrations = False

    def _create_kelaas(self, title, owner, gender, inv_code, **extra_fields):
        kelass = self.model(
            title=title,
            gender=gender,
            owner=owner,
            invite_code=inv_code,
            **extra_fields,
        )
        kelass.save(using=self._db)
        return kelass

    def create(self, title, owner, gender, **extra_fields):
        inv_code = self.generate_invite_code()

        return self._create_kelaas(title, owner, gender, inv_code, **extra_fields)

    def generate_invite_code(self):
        invite_code = self._gen_inv_code()

        while self.filter(invite_code=invite_code).exists():
            invite_code = self._gen_inv_code()
        return invite_code

    @classmethod
    def _gen_inv_code(cls):
        return get_random_string(
            length=5,
            allowed_chars='123456789QWERTYUIOPASDFGHJKLZXCVBNM',
        )
