from django.core.management.base import BaseCommand
from django.db.models import Count

from apps.user.models import User


class Command(BaseCommand):
    help = "update user guide keys"

    def show_common_names(self):
        res = User.objects.all().values('first_name').annotate(count=Count('first_name')).order_by('-count')
        print('Number of diffrent names: %s' % res.count())

        for user in res:
            print("{} : {}".format(user['first_name'], user['count']))

    def handle(self, *args, **options):
        self.show_common_names()
