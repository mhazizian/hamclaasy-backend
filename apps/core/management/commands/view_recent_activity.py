from os.path import basename

from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.file import public_files
from apps.file.models import File
from apps.klass.models import Class
from apps.post.models import Post
from apps.user.models import User


class Command(BaseCommand):
    help = "View recent activity"

    def view_recent_activity(self):
        last_hour = timezone.now() - timedelta(hours=1)
        yesterday = timezone.now() - timedelta(hours=24)
        last_week = timezone.now() - timedelta(days=7)
        last_month = timezone.now() - timedelta(days=30)

        print("- User Count")
        print("     All: " + str(User.objects.all().count()))
        print("     Teacher: " + str(User.objects.filter(is_teacher=True).count()))
        print("     Parent: " + str(User.objects.filter(is_parent=True).count()))
        print("     Student: " + str(User.objects.filter(is_student=True).count()))
        print("")

        # print("- Active User")
        # print("     Teacher")
        # print("         in Last Day: " + str(User.objects.filter(is_teacher=True, last_login__gt=yesterday).count()))
        # print("         in Last Week: " + str(User.objects.filter(is_teacher=True, last_login__gt=last_week).count()))
        # print("     Parent")
        # print("         in Last Day: " + str(User.objects.filter(is_parent=True, last_login__gt=yesterday).count()))
        # print("         in Last Week: " + str(User.objects.filter(is_parent=True, last_login__gt=last_week).count()))

        print("")
        print("- Recent Activities")
        print("     Created Classes")
        print("         in Last Day: " + str(Class.objects.filter(create_date__gt=yesterday).count()))
        print("         in Last Week: " + str(Class.objects.filter(create_date__gt=last_week).count()))
        print("     Created Posts")
        print("         in Last Day: " + str(Post.objects.filter(create_date__gt=yesterday).count()))
        print("         in Last Week: " + str(Post.objects.filter(create_date__gt=last_week).count()))

        post_count = 0
        clapp_count = 0
        for post in Post.objects.filter(create_date__gt=last_week):
            clapp_count += post.like_count
            if post.like_count != 0:
                post_count += 1
        print("     Given {clapp_count} to {post_count} post in last week".format(clapp_count=clapp_count,
                                                                                  post_count=post_count))

    def handle(self, *args, **options):
        self.view_recent_activity()
