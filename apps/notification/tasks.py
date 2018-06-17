from __future__ import absolute_import, unicode_literals
from celery import shared_task
from fcm_django.models import FCMDevice

from apps.user.models import User
from utils.notification import get_user_query_list


@shared_task
def send_message_to_user(user_id, client_type=None, **kwargs):
    query_context = dict(
        user_id=user_id,
    )
    if client_type:
        query_context['type'] = client_type

    FCMDevice.objects.filter(**query_context).send_message(**kwargs)

    # devices = FCMDevice.objects.filter(**query_context)
    #
    # for device in devices:
    #     device.send_message(**kwargs)


@shared_task
def send_message_to_users(users_id, **kwargs):
    FCMDevice.objects.filter(user_id__in=users_id).send_message(**kwargs)


@shared_task
def send_multicast_notification_using_query_filter(query_filter, android_notification_content,
                                                   web_notification_content):
    user_list = get_user_query_list(query_filter)

    FCMDevice.objects.filter(user__in=user_list, type='android').send_message(**android_notification_content)
    FCMDevice.objects.filter(user__in=user_list, type='web').send_message(**web_notification_content)

    # for user in user_list:
    #     send_message_to_user(
    #         user_id=user.id,
    #         **android_notification_content
    #     )
    #
    #     send_message_to_user(
    #         user_id=user.id,
    #         **web_notification_content
    #     )


@shared_task
def send_multicast_notification_using_user_type(user_type, android_notification_content, web_notification_content):
    filter_context = dict(
        is_student=False,
        is_staff=False,
    )

    if user_type == 'teacher':
        filter_context['is_teacher'] = True
    if user_type == 'parent':
        filter_context['is_parent'] = True

    user_list = User.objects.filter(**filter_context)

    FCMDevice.objects.filter(user__in=user_list, type='android').send_message(**android_notification_content)
    FCMDevice.objects.filter(user__in=user_list, type='web').send_message(**web_notification_content)

    # for user in user_list:
    #     send_message_to_user(
    #         user_id=user.id,
    #         **android_notification_content
    #     )
    #
    #     send_message_to_user(
    #         user_id=user.id,
    #         **web_notification_content
    #     )
