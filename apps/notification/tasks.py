from __future__ import absolute_import, unicode_literals
import logging

from celery import shared_task
from fcm_django.models import FCMDevice
from apps.user.models import User
from utils.notification import get_user_query_list

logger = logging.getLogger('notification')


@shared_task
def send_message_to_user(user_id, client_type=None, excluded_device_ids=None, **kwargs):
    query_context = dict(
        user_id=user_id,
    )
    if client_type:
        query_context['type'] = client_type

    if excluded_device_ids:
        res = FCMDevice.objects.filter(**query_context).exclude(device_id__in=excluded_device_ids) \
            .send_message(**kwargs)
    else:
        res = FCMDevice.objects.filter(**query_context).send_message(**kwargs)

    logger.info(
        'notification_log',
        exc_info=False,
        extra=dict(
            user_id=user_id,
            result=res,
            query_context=query_context,
            notification_data=kwargs
        )
    )


@shared_task
def send_message_to_users(users, client_type=None, **kwargs):
    query_context = dict(
        user__in=users,
    )
    if client_type:
        query_context['type'] = client_type

    res = FCMDevice.objects.filter(**query_context).send_message(**kwargs)

    logger.info(
        'notification_log',
        exc_info=False,
        extra=dict(
            users_id=[user.id for user in users],
            result=res,
            query_context=query_context,
            notification_data=kwargs
        )
    )


@shared_task
def send_message_to_users_by_id(users_id, client_type=None, **kwargs):
    query_context = dict(
        user_id__in=users_id,
    )
    if client_type:
        query_context['type'] = client_type

    res = FCMDevice.objects.filter(**query_context).send_message(**kwargs)

    logger.info(
        'notification_log',
        exc_info=False,
        extra=dict(
            users_id=users_id,
            result=res,
            query_context=query_context,
            notification_data=kwargs
        )
    )


@shared_task
def send_multicast_notification_using_query_filter(query_filter, android_notification_content,
                                                   web_notification_content):
    user_list = get_user_query_list(query_filter)

    android_res = FCMDevice.objects.filter(user__in=user_list, type='android').send_message(
        **android_notification_content)
    web_res = FCMDevice.objects.filter(user__in=user_list, type='web').send_message(**web_notification_content)

    logger.info(
        'multicast_notification_log',
        exc_info=False,
        extra=dict(
            users_id=[user.id for user in user_list],
            user_query_filter=query_filter,
            result_android=android_res,
            result_web=web_res,
            web_notification_data=web_notification_content,
            android_notification_data=android_notification_content,
        )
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
        'multicast_notification_log',
        exc_info=False,
        extra=dict(
            users_id=[user.id for user in user_list],
            user_query_filter=filter_context,
            result_android=android_res,
            result_web=web_res,
            web_notification_data=web_notification_content,
            android_notification_data=android_notification_content,
        )
    )
