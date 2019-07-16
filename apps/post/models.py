from django.db import models, transaction, IntegrityError
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from apps.file.models import File
from apps.post.managers import PostManager
from apps.post.tasks import reduce_post_unread_count
from apps.user.models import User

from django.contrib.postgres.fields import ArrayField, JSONField

from utils.common import convert_to_file_object

from datetime import datetime, timedelta, date

TYPE_CHOICES = (
    ('S', "Story"),
    ('A', "Announcement"),
)

EMOJI_CHOICES = (
    ('E1', 'Like emoji'),
    ('E2', 'Dislike emoji'),
    ('E3', 'Happy emoji'),
    ('E4', 'Love emoji'),
)
MAX_LIKE_COUNT_FOR_USER = 50


def get_empty_dic():
    return {}


def get_empty_list():
    return []


class Post(models.Model):
    title = models.CharField(
        _("Post title"),
        max_length=100,
        blank=True,
        default="",
    )
    description = models.CharField(
        _("Post description"),
        max_length=1500,
        blank=True,
    )
    type = models.CharField(
        _("Post type"),
        max_length=1,
        choices=TYPE_CHOICES,
    )
    create_date = models.DateTimeField(default=timezone.now)
    emoji_count = JSONField(default=get_empty_dic)
    like_count = models.IntegerField(default=0)

    writer = models.ForeignKey(
        User,
        related_name='written_posts',
        related_query_name='written_post',
        null=True,
        on_delete=models.SET_NULL
    )
    klass = models.ForeignKey(
        'klass.Class',
        related_name='posts',
        related_query_name='published_post',
        on_delete=models.CASCADE
    )
    users = models.ManyToManyField(
        User,
        through='PostUserActivity',
        related_name="posts",
        blank=True,
    )

    files = models.ManyToManyField(File)

    objects = PostManager()

    @property
    def klass_info(self):
        return self.klass

    @property
    def files_link(self):
        return [{
            'uuid': file.uuid,
            'link': file.link,
            'orig_name': file.orig_name,
            'meta': file.meta,
        } for file in self.files.all().order_by('id')]

    @property
    def seen_count(self):
        return self.users.count()

    @property
    def likes(self):
        return [
            {
                'user': obj.user_id,
                'user_first_name': obj.user.first_name,
                'user_last_name': obj.user.last_name,
                'user_image_link': obj.user.image_link,
                'like_count': obj.like_count
            } for obj in
            PostUserActivity.objects.filter(post=self)
        ]

    def update_emoji(self, user, emoji):
        # TODO: implement validation on emoji_choices
        user_activity = self._get_or_create_user_activity(user)
        if not user_activity.add_emoji(emoji):
            return

        if emoji in self.emoji_count:
            self.emoji_count[emoji] += 1
        else:
            self.emoji_count[emoji] = 1

        self.save()

    def see(self, user):
        self._get_or_create_user_activity(user)

    def set_files(self, files_uuid):
        new_files = convert_to_file_object(files_uuid)

        for post_file in self.files.all():
            if not (post_file.uuid in files_uuid):
                self.files.remove(post_file)
                post_file.delete()

        for new_file in new_files:
            self.files.add(new_file)

    def inc_like(self, user, count):
        user_activity = self._get_or_create_user_activity(user)
        _count = min(user_activity.like_count + count, MAX_LIKE_COUNT_FOR_USER) - user_activity.like_count

        with transaction.atomic():
            post = Post.objects.select_for_update().get(id=self.id)
            post.like_count += _count
            post.save()

        user_activity.like_count += _count
        user_activity.save()

        return user_activity.like_count

    def my_like_count(self, user):
        try:
            user_activity = PostUserActivity.objects.get(post=self, user=user)
        except PostUserActivity.DoesNotExist:
            return 0

        return user_activity.like_count

    def i_have_seen(self, user):
        return PostUserActivity.objects.filter(post=self, user=user).exists()

    def _get_or_create_user_activity(self, user):
        if PostUserActivity.objects.filter(post=self, user=user).exists():
            return PostUserActivity.objects.get(post=self, user=user)
        else:
            """
            when multiple request to seen a post from a user arrives together,
            still the PostUserActivity object is not created so:
                for all requests, we will try to create PostUserActivity object!
            """
            # TODO : replace to temporary solution with a better one:
            try:
                res = PostUserActivity.create(user=user, post=self)
            except IntegrityError:
                return PostUserActivity.objects.get(post=self, user=user)

            reduce_post_unread_count.delay(post_id=self.id, user_id=user.id)
            return res

    def delete(self, **kwargs):
        for file in self.files.all():
            file.delete()
        super(Post, self).delete()

    @classmethod
    def post_count_last7days(cls, klass):
        post_per_day_chart = {}
        for past_day in range(0, 7):
            count_post_in_past_day = cls.objects.filter(klass__exact=klass, create_date__date=date.today()-timedelta(days=past_day)).count()
            post_per_day_chart[past_day] = count_post_in_past_day
        return post_per_day_chart


class PostUserActivity(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    seen_date = models.DateTimeField(default=timezone.now)
    like_count = models.IntegerField(default=0)
    emojis = ArrayField(
        models.CharField(
            max_length=2,
            choices=EMOJI_CHOICES,
        ),
        default=get_empty_list
    )

    def has_emoji(self, emoji):
        for e in self.emojis:
            if e == emoji:
                return True
        return False

    def add_emoji(self, emoji):
        if self.has_emoji(emoji):
            return False
        self.emojis.append(emoji)
        self.save()
        return True

    def set_like_count(self, count):
        self.like_count = min(count, MAX_LIKE_COUNT_FOR_USER)
        self.save()

    @classmethod
    def create(cls, user, post):
        user_activity = PostUserActivity(
            post=post,
            user=user,
        )
        user_activity.save()
        return user_activity

    class Meta:
        db_table = 'post_post_user_activity'
        unique_together = ("post", "user")
        ordering = ['-seen_date']


class PostStatistics(Post):
    class Meta:
        proxy = True
        verbose_name = 'Post Statistics'
        verbose_name_plural = 'Posts Statistics'
