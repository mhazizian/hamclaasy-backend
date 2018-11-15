import random

from django.db import models
from apps.badge.models import Badge
from apps.conversation.models import Conversation
from apps.file.models import File
from apps.file.public_files import student_avatars_male_grayscale, student_avatars_female_grayscale, \
    class_banner_category
from apps.klass.tasks import announce_class_posts_to_new_student
from apps.user.models import User
from utils import exc
from utils.common import normalize_mobile
from utils.sms import send_class_invite_code_sms


class ClassManager(models.Manager):
    use_in_migrations = False

    def _create_class(self, school_name, title, owner, gender, image, banner, description=None, **extra_fields):
        if (not title) and (not school_name):
            raise exc.CreateClassNoDataException

        klass = self.model(
            school_name=school_name,
            title=title,
            gender=gender,
            owner=owner,
            image=image,
            banner=banner,
            description=description,
            **extra_fields,
        )
        klass.save(using=self._db)
        Badge.init_klass(klass)
        return klass

    def create(self, owner, gender, image_uuid, description=None, school_name=None, title=None, **extra_fields):
        image = File.get_by_uuid(image_uuid)
        banner = self.get_banner_file(gender, extra_fields.get('is_test_class', False))

        return self._create_class(school_name, title, owner, gender, image, banner, description, **extra_fields)

    @classmethod
    def get_banner_file(cls, gender, is_test_class):
        if is_test_class:
            banner_uuid = random.choice(class_banner_category['Ex'])['uuid']
        else:
            banner_uuid = random.choice(class_banner_category[gender])['uuid']

        banner = File.get_by_uuid(banner_uuid)
        return banner


class ClassStudentMembershipManager(models.Manager):
    use_in_migrations = False

    def create(self, klass, student, join_method, mother_mobile=None, father_mobile=None,
               announce_posts_to_new_student=True, **extra_fields):
        if mother_mobile:
            mother_mobile = normalize_mobile(mother_mobile)

        if father_mobile:
            father_mobile = normalize_mobile(father_mobile)

        membership = self.model(
            klass=klass,
            student=student,

            # student local information
            first_name=student.first_name,
            last_name=student.last_name,
            gender=student.gender,

            mother=student.mother,
            father=student.father,
            image=student.image,

            mother_mobile=mother_mobile,
            father_mobile=father_mobile,
            join_method=join_method,
            **extra_fields,
        )
        membership.save(using=self._db)

        student.update_joined_classes_list()

        if announce_posts_to_new_student:
            announce_class_posts_to_new_student(klass_id=klass.id, student_id=student.id)

        Conversation.objects.create(
            klass=klass,
            student=student
        )

        # TODO : send class invite code through Celery.
        """
        sending sms must be in try-except block
        to avoid returning error instead of success message when student is completely created
        """
        try:
            if mother_mobile:
                send_class_invite_code_sms(mother_mobile, membership.invite_code)
        except exc.SmsServerNotRespondingException:
            pass

        try:
            if father_mobile:
                send_class_invite_code_sms(father_mobile, membership.invite_code)
        except exc.SmsServerNotRespondingException:
            pass

        return membership

    def create_student(self, klass, first_name, last_name, join_method, gender=None, mother_mobile=None,
                       father_mobile=None):
        if klass.gender == 'B' and gender is None:
            raise exc.StudentGenderIsRequiredForMixedClassesException

        gender = klass.gender if klass.gender != 'B' else gender
        if gender == 'F':
            image_uuid = random.choice([obj['uuid'] for obj in student_avatars_female_grayscale])
        else:
            image_uuid = random.choice([obj['uuid'] for obj in student_avatars_male_grayscale])

        klass_story_count = klass.posts.filter(type='S').count()
        klass_announcement_count = klass.posts.filter(type='A').count()

        student = User.objects.create_user(
            username=None,
            password='',
            first_name=first_name,
            last_name=last_name,
            gender=gender,
            image=File.objects.get(uuid=image_uuid),
            is_student=True,

            new_story_count_for_mother=klass_story_count,
            new_story_count_for_father=klass_story_count,
            new_announcement_count_for_mother=klass_announcement_count,
            new_announcement_count_for_father=klass_announcement_count,
        )
        return self.create(klass, student, join_method, mother_mobile, father_mobile)
