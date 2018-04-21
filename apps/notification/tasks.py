from __future__ import absolute_import, unicode_literals
from celery import shared_task
from fcm_django.models import FCMDevice

from apps.user.models import User


@shared_task
def send_message_to_user(user_id, client_type=None, **kwargs):
    query_context = dict(
        user_id=user_id,
    )
    if client_type:
        query_context['type'] = client_type

    devices = FCMDevice.objects.filter(**query_context)

    for device in devices:
        device.send_message(**kwargs)

    # TODO : check why this type doesn't work properly
    # FCMDevice.objects.filter(user_id=user_id).all().send_message(**kwargs)


@shared_task
def send_message_to_users(users_id, **kwargs):
    FCMDevice.objects.filter(user_id__in=users_id).all().send_message(**kwargs)


def get_teacher_query_list(query_filter):
    filter_context = dict(
        is_student=False,
        is_teacher=True,
        is_staff=False
    )
    if query_filter['contacts']['gender__male'] and not query_filter['contacts']['gender__female']:
        filter_context['gender'] = 'M'

    if query_filter['contacts']['gender__female'] and not query_filter['contacts']['gender__male']:
        filter_context['gender'] = 'F'

    teachers = {}
    for teacher in User.objects.filter(**filter_context):
        teachers[teacher] = dict(
            klass_grade=False,
            klass_gender=False,
            school=False
        )

    for teacher, filter_dic in teachers.items():
        for klass in teacher.owned_classes.all():
            if query_filter['classes']['grade'] == 'all':
                filter_dic['klass_grade'] = True

            if query_filter['classes']['gender'] == 'all':
                filter_dic['klass_gender'] = True

            if query_filter['school']['name'] == '':
                filter_dic['school'] = True

            if klass.grade == query_filter['classes']['grade']:
                filter_dic['klass_grade'] = True

            if klass.gender == query_filter['classes']['gender']:
                filter_dic['klass_gender'] = True

            if klass.school_name and klass.school_name.find(query_filter['school']['name']) != -1:
                filter_dic['school'] = True

    teacher_query_list = []
    for teacher, filter_dic in teachers.items():
        if filter_dic['klass_grade'] and filter_dic['klass_gender'] and filter_dic['school']:
            teacher_query_list.append(teacher)

    return teacher_query_list


def get_parent_query_list(query_filter):
    filter_context = dict(
        is_student=False,
        is_parent=True,
        is_staff=False
    )
    if query_filter['contacts']['gender__male'] and not query_filter['contacts']['gender__female']:
        filter_context['gender'] = 'M'

    if query_filter['contacts']['gender__female'] and not query_filter['contacts']['gender__male']:
        filter_context['gender'] = 'F'

    parents = {}
    for parent in User.objects.filter(**filter_context):
        parents[parent] = dict(
            klass_grade=False,
            klass_gender=False,
            school=False
        )

    for parent, filter_dic in parents.items():
        for child in parent.childes.all():
            for klass in child.joined_classes.all():
                if query_filter['classes']['grade'] == 'all':
                    filter_dic['klass_grade'] = True

                if query_filter['classes']['gender'] == 'all':
                    filter_dic['klass_gender'] = True

                if query_filter['school']['name'] == '':
                    filter_dic['school'] = True

                if klass.grade == query_filter['classes']['grade']:
                    filter_dic['klass_grade'] = True

                if klass.gender == query_filter['classes']['gender']:
                    filter_dic['klass_gender'] = True

                if klass.school_name and klass.school_name.find(query_filter['school']['name']) != -1:
                    filter_dic['school'] = True

    parent_query_list = []
    for teacher, filter_dic in parents.items():
        if filter_dic['klass_grade'] and filter_dic['klass_gender'] and filter_dic['school']:
            parent_query_list.append(teacher)

    return parent_query_list


def get_all_users_query_list(query_filter):
    filter_context = dict(
        is_student=False,
        is_staff=False
    )
    return User.objects.filter(**filter_context)


@shared_task
def send_multicast_notification(multicast_notification_id):
    from apps.notification.models import MulticastNotification

    multicast_notification = MulticastNotification.objects.get(id=multicast_notification_id)

    user_list = []
    if multicast_notification.query_filter['contacts']['type'] == 'parent':
        user_list = get_parent_query_list(multicast_notification.query_filter)

    if multicast_notification.query_filter['contacts']['type'] == 'teacher':
        user_list = get_teacher_query_list(multicast_notification.query_filter)

    if multicast_notification.query_filter['contacts']['type'] == 'all':
        user_list = get_all_users_query_list(multicast_notification.query_filter)

    for user in user_list:
        send_message_to_user(
            user_id=user.id,
            title=multicast_notification.title,
            body=multicast_notification.body,
            color="#FF599E",
            click_action="app_tech.hamkelasi.Start",
            data=dict(
                key="SystemNotification"
            )
        )
