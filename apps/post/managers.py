from django.db import models

from apps.file.models import File
from utils import exc
from .tasks import announce_new_post_to_audience


class PostManager(models.Manager):
    use_in_migrations = False

    def _create_post(self, title, description, type, files, announce_to_audience=True, **extra_fields):
        post = self.model(
            title=title,
            description=description,
            type=type,
            **extra_fields,
        )
        post.save(using=self._db)

        for file in files:
            post.files.add(file)
        post.save()

        if announce_to_audience:
            announce_new_post_to_audience(post.id)
        return post

    def create(self, type, files_uuid, title='', description='', announce_to_audience=True, **extra_fields):
        files = []
        try:
            for file_uuid in files_uuid:
                files.append(File.objects.get(uuid=file_uuid))
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        if files == [] and (description == '' or description is None):
            raise exc.CreatePostNoDataException

        post = self._create_post(title, description, type, files, announce_to_audience, **extra_fields)
        return post
