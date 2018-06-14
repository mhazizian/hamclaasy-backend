from apps.badge.models import Badge
from apps.file.models import File
from apps.file.public_files import badge_images


def add_initial_badges_to_class(sender, klass, **kwargs):
    for item in badge_images:
        image = File.objects.get(uuid=item['uuid'])
        badge = Badge(
            title=item['title'],
            image=image,
            klass=klass,
            creator=klass.owner,
            create_date=klass.create_date
        )
        badge.save()
