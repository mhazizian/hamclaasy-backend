from __future__ import absolute_import, unicode_literals
import logging

from celery import shared_task
from fcm_django.models import FCMDevice
from apps.user.models import User
from utils.notification import get_user_query_list

logger = logging.getLogger('notification')


@shared_task
def send_message_to_user(user_id, client_type=None, **kwargs):
    query_context = dict(
        user_id=user_id,
    )
    if client_type:
        query_context['type'] = client_type

    res = FCMDevice.objects.filter(**query_context).send_message(**kwargs)
    print("going for log. single")
    logger.info(
        'send notification to user_id:{}'.format(user_id),
        # extra=dict(
        #     res=res,
        #     query_context=query_context,
        #     message_data=kwargs
        # )
    )


@shared_task
def send_message_to_users(users, client_type=None, **kwargs):
    query_context = dict(
        user__in=users,
    )
    if client_type:
        query_context['type'] = client_type

    res = FCMDevice.objects.filter(**query_context).send_message(**kwargs)

    print("going for log.")
    logger.info(
        'send notification to users:{}'.format(users),
        # extra=dict(
        #     res=res,
        #     query_context=query_context,
        #     message_data=kwargs
        # )
    )


@shared_task
def send_multicast_notification_using_query_filter(query_filter, android_notification_content,
                                                   web_notification_content):
    user_list = get_user_query_list(query_filter)

    android_res = FCMDevice.objects.filter(user__in=user_list, type='android').send_message(
        **android_notification_content)
    web_res = FCMDevice.objects.filter(user__in=user_list, type='web').send_message(**web_notification_content)

    logger.info(
        'send multicast_notification using query_filter',
        # extra=dict(
        #     users=user_list,
        #     query_filter=query_filter,
        #     res=(android_res | web_res),
        #     web_message_data=web_notification_content,
        #     android_message_data=android_notification_content
        # )
    )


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

    # inOrder to avoid sending notification for user which has updated to latest android version user the code below"
    #
    # FCMDevice.objects.filter(user__in=user_list, type='android')\
    #     .exclude(name__regex=r'^' + settings.ANDROID_LATEST_VER + r'')\
    #     .send_message(**android_notification_content)

    android_res = FCMDevice.objects.filter(user__in=user_list, type='android').send_message(
        **android_notification_content)
    web_res = FCMDevice.objects.filter(user__in=user_list, type='web').send_message(**web_notification_content)

    logger.info(
        'send multicast_notification using query_filter',
        # extra=dict(
        #     users=user_list,
        #     user_type=user_type,
        #     res=(android_res | web_res),
        #     web_message_data=web_notification_content,
        #     android_message_data=android_notification_content
        # )
    )
