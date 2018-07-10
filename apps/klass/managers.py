from django.db import models
from apps.badge.models import Badge
from apps.conversation.models import Conversation
from apps.file.models import File
from apps.klass.tasks import announce_class_posts_to_new_student
from apps.user.models import User
from utils import exc
from utils.common import normalize_mobile


class ClassManager(models.Manager):
    use_in_migrations = False

    def _create_class(self, school_name, title, owner, gender, image, description=None, **extra_fields):
        if (not title) and (not school_name):
            raise exc.CreateClassNoDataException

        klass = self.model(
            school_name=school_name,
            title=title,
            gender=gender,
            owner=owner,
            image=image,
            description=description,
            **extra_fields,
        )
        klass.save(using=self._db)
        Badge.init_klass(klass)
        return klass

    def create(self, owner, gender, image_uuid, description=None, school_name=None, title=None, **extra_fields):
        try:
            image = File.objects.get(uuid=image_uuid)
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        return self._create_class(school_name, title, owner, gender, image, description, **extra_fields)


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
        klass.update_parents_list()

        if announce_posts_to_new_student:
            announce_class_posts_to_new_student(klass_id=klass.id, student_id=student.id)

        if mother_mobile or father_mobile:
            pass
            # TODO : send class invite code through sms to given parents mobiles

        Conversation.create(
            klass=klass,
            student=student
        )

        return membership

    def create_student(self, klass, first_name, last_name, join_method, gender=None, mother_mobile=None,
                       father_mobile=None):
        if klass.gender == 'B' and gender is None:
            raise exc.StudentGenderIsRequiredForMixedClassesException

        student = User.objects.create_user(
            username=None,
            password='',
            first_name=first_name,
            last_name=last_name,
            gender=(klass.gender if klass.gender != 'B' else gender),
            # TODO : change following uuid to a grayScale avatar:
            image=File.objects.get(uuid='fa5fbf76-01cb-4a96-b86b-8bde83c66bf4'),
            is_student=True
        )
        return self.create(klass, student, join_method, mother_mobile, father_mobile)
