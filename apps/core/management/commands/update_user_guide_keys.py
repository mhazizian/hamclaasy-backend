from django.core.management.base import BaseCommand

from apps.user.models import User, get_default_user_guide_state


class Command(BaseCommand):
    help = "update user guide keys"

    def update_user_guide_keys(self):
        default_user_guide_dic = get_default_user_guide_state()

        for user in User.objects.all():
            for key in default_user_guide_dic:
                if not (key in user.user_guide_seen_state):
                    user.user_guide_seen_state[key] = default_user_guide_dic[key]

            user.save()

        print('- Update UserGuide keys Successful')

    def handle(self, *args, **options):
        self.update_user_guide_keys()
