from django.core.management import BaseCommand

from apps.conversation.models import Message
from apps.klass.models import Class
from apps.post.models import Post
from apps.user.models import User


class Command(BaseCommand):
    help = "Update Some of Users Field for Use in User Admin Page"

    def update_user_fileds(self):
        users = User.objects.all()
        klasses = Class.objects.all()
        posts = Post.objects.all()
        messages = Message.objects.all()

        for user in users:
            user_klasses_count = klasses.filter(owner=user).count()

            user_posts = posts.filter(writer=user)
            user_posts_count = user_posts.count()

            user_like_count = 0
            for post in user_posts:
                user_like_count += post.like_count

            user_messages_count = messages.filter(sender=user).count()

            user.klass_count = user_klasses_count
            user.post_count = user_posts_count
            user.like_count = user_like_count
            user.message_count = user_messages_count

            user.save()

        print('- Update User Fields(klass count, post count, like count, message count) Successful')

    def handle(self, *args, **options):
        self.update_user_fileds()