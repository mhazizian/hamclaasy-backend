from rest_framework import serializers

from apps.notification.tasks import send_message_to_user, send_multicast_notification_using_query_filter, \
    send_multicast_notification_using_user_type, send_message_to_users, send_message_to_users_by_id


class NotificationSender:
    class NewMessage:
        KEY = "NewMessage"

        # ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Chat"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'

        WEB_CLICK_ACTION = "https://web.hamclassy.ir/{type}/conversation/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, parent_receivers, teacher_receivers, message, conversation):
            teacher_web_click_action = self.WEB_CLICK_ACTION.format(type='teacher', id=conversation.id)
            parent_web_click_action = self.WEB_CLICK_ACTION.format(type='parent', id=conversation.id)

            notification_data, notification_dict = self.get_notification_dicts(
                message=message,
                conversation=conversation,
                is_for_parent=True
            )
            self.send_new_message_android(parent_receivers, notification_data, notification_dict)
            self.send_new_message_web(parent_receivers, notification_data, notification_dict,
                                      web_click_action=parent_web_click_action)

            notification_data, notification_dict = self.get_notification_dicts(
                message=message,
                conversation=conversation,
                is_for_parent=False
            )
            self.send_new_message_android(teacher_receivers, notification_data, notification_dict)
            self.send_new_message_web(teacher_receivers, notification_data, notification_dict,
                                      web_click_action=teacher_web_click_action)

        def get_notification_dicts(self, message, conversation, is_for_parent):
            notification_data = dict(
                key=self.KEY,
                sender=None,
                conversation_id=conversation.id,
                create_date=serializers.DateTimeField().to_representation(message.create_date),
            )
            notification_dict = dict(
                body=message.text,
            )

            if is_for_parent:
                notification_data['role'] = 'parent'
            else:
                notification_data['role'] = 'teacher'

            if message.sender:
                notification_data['sender'] = dict(
                    id=message.sender_id,
                    first_name=message.sender.first_name,
                    last_name=message.sender.last_name,
                    gender=message.sender.gender,
                    link=message.sender.image_link
                )

            # TODO : when sender is father or mother, show appropriate message related to student info
            if not message.sender:
                notification_dict['title'] = conversation.get_notification_title_for_system_message()
            elif is_for_parent:
                notification_dict['title'] = conversation.get_notification_title_for_parents()
            else:
                notification_dict['title'] = conversation.get_notification_title_for_teachers(
                    sender_id=message.sender_id)

            return notification_data, notification_dict

        def send_new_message_android(self, receivers, notification_data, notification_dict):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='android',
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                # tag="NewMessage_" + str(notification_data['conversation_id']),
                data=notification_data,
                **notification_dict
            )

        def send_new_message_web(self, receivers, notification_data, notification_dict, web_click_action=None):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='web',
                click_action=(web_click_action if web_click_action else self.WEB_CLICK_ACTION),
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

    class NewJoinClassRequest:
        KEY = "JoinClassRequest"

        # ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Home"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'

        WEB_CLICK_ACTION = "https://web.hamclassy.ir/"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, receiver_id, klass, student):
            notification_data = {
                'key': self.KEY,
                'student': {
                    "id": student.id,
                    "first_name": student.first_name,
                    "last_name": student.last_name,
                    "gender": student.gender,
                    "link": student.image_link
                },
                'class': {
                    "id": klass.id,
                    "school_name": klass.school_name,
                    "title": klass.title,
                    "grade": klass.grade_caption,
                    "image": klass.image_link
                }
            }

            notification_dict = dict(
                title="درخواست عضویت در کلاس",
                body="{student} می خواهد در کلاس {klass} عضو شود".format(
                    klass=klass.caption,
                    student=str(student)
                ),
            )

            self.send_new_join_req_android(receiver_id, notification_data, notification_dict)
            self.send_new_join_req_web(receiver_id, notification_data, notification_dict)

        def send_new_join_req_android(self, receiver_id, notification_data, notification_dict):
            send_message_to_user.delay(
                user_id=receiver_id,
                client_type='android',
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                data=notification_data,
                **notification_dict
            )

        def send_new_join_req_web(self, receiver_id, notification_data, notification_dict):
            send_message_to_user.delay(
                user_id=receiver_id,
                client_type='web',
                click_action=self.WEB_CLICK_ACTION,
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

    class SystemNotification:
        KEY = "SystemNotification"

        # ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Start"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'

        WEB_CLICK_ACTION = "https://web.hamclassy.ir/"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, title, body, query_filter):
            notification_data = dict(
                key=self.KEY
            )
            notification_dict = dict(
                title=title,
                body=body,
            )

            android_notification_content = dict(
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                data=notification_data,
                **notification_dict
            )

            web_notification_content = dict(
                click_action=self.WEB_CLICK_ACTION,
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

            send_multicast_notification_using_query_filter(
                query_filter=query_filter,
                web_notification_content=web_notification_content,
                android_notification_content=android_notification_content
            )

    class ContentNotification:
        KEY = "NewContent"

        # ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Content"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'

        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, content_id, title, body, audience_type):
            notification_data = dict(
                key=self.KEY,
                content_id=content_id,
            )
            notification_dict = dict(
                title=title,
                body=body,
            )

            android_notification_content = dict(
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                data=notification_data,
                **notification_dict
            )

            web_notification_content = dict(
                click_action=self.WEB_CLICK_ACTION.format(id=content_id),
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

            send_multicast_notification_using_user_type(
                user_type=audience_type,
                web_notification_content=web_notification_content,
                android_notification_content=android_notification_content
            )

    class PostNotification:
        KEY = "NewPost"

        ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Content"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'

        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, post_id, klass_id, title, body, receivers_id):
            notification_data = dict(
                key=self.KEY,
                post_id=post_id,
                klass_id=klass_id
            )
            notification_dict = dict(
                title=title,
                body=body,
            )

            self.send_new_message_android(
                receivers_id=receivers_id,
                notification_data=notification_data,
                notification_dict=notification_dict
            )
            self.send_new_message_web(
                receivers_id=receivers_id,
                notification_data=notification_data,
                notification_dict=notification_dict,
            )

        def send_new_message_android(self, receivers_id, notification_data, notification_dict):
            if len(receivers_id) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=receivers_id,
                client_type='android',
                click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                data=notification_data,
                **notification_dict
            )

        def send_new_message_web(self, receivers_id, notification_data, notification_dict, web_click_action=None):
            if len(receivers_id) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=receivers_id,
                client_type='web',
                click_action=(web_click_action if web_click_action else self.WEB_CLICK_ACTION),
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

    class StoryNotification(PostNotification):
        KEY = "NewStory"
        ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Content"
        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"

    class AnnouncementNotification(PostNotification):
        KEY = "NewPooshe"
        ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Content"
        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"

    class BadgeNotification:
        KEY = "NewBadge"

        # ANDROID_CLICK_ACTION = "app_tech.hamkelasi.Content"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'

        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, child, badge, receivers):
            notification_data = dict(
                key=self.KEY,
                child_id=child.id,
                badge_id=badge.id,
            )

            notification_dict = dict(
                title="نشان جدید برای {}".format(child.first_name),
                body="{user_name} نشان {badge_caption} را در کلاس {class_caption} دریافت کرد".format(
                    user_name=child.first_name,
                    badge_caption=badge.title,
                    class_caption=badge.klass.caption
                ),
            )

            self.send_new_message_android(receivers, notification_data, notification_dict)
            self.send_new_message_web(receivers, notification_data, notification_dict)

        def send_new_message_android(self, receivers, notification_data, notification_dict):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='android',
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                # tag="NewMessage_" + str(notification_data['conversation_id']),
                data=notification_data,
                **notification_dict
            )

        def send_new_message_web(self, receivers, notification_data, notification_dict, web_click_action=None):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='web',
                click_action=(web_click_action if web_click_action else self.WEB_CLICK_ACTION),
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

    class TaskNotification:
        KEY = "NewTask"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'
        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, child, task, receivers):
            notification_data = dict(
                key=self.KEY,
                child_id=child.id,
                task_id=task.id,
            )

            notification_dict = dict(
                title="تکلیف جدید برای {}".format(child.first_name),
                body="تکلیف {{task_caption}} برای {{user_name}} در کلاس {{class_caption}} تعیین شده است.".format(
                    user_name=child.first_name,
                    task_caption=task.title,
                    class_caption=task.klass.caption
                ),
            )

            self.send_new_message_android(receivers, notification_data, notification_dict)
            self.send_new_message_web(receivers, notification_data, notification_dict)

        def send_new_message_android(self, receivers, notification_data, notification_dict):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='android',
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                # tag="NewMessage_" + str(notification_data['conversation_id']),
                data=notification_data,
                **notification_dict
            )

        def send_new_message_web(self, receivers, notification_data, notification_dict, web_click_action=None):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='web',
                click_action=(web_click_action if web_click_action else self.WEB_CLICK_ACTION),
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

    class ExpirationTaskNotification:
        KEY = "NewTask"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'
        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, task):
            notification_data = dict(
                key=self.KEY,
                task_id=task.id,
            )

            notification_dict = dict(
                title="اتمام مهلت تحویل  {}".format(task.title),
                body="مهلت انجام تکلیف {task_title} در کلاس {class_caption} به اتمام رسیده است .".format(
                    task_title=task.title,
                    class_caption=task.klass.caption
                ),
            )
            teacher_id = task.creator.id
            self.send_task_expiration_message_android(teacher_id, notification_data, notification_dict)
            self.send_task_expiration_message_web(teacher_id, notification_data, notification_dict)

        def send_task_expiration_message_android(self, teacher_id, notification_data, notification_dict):
            send_message_to_user.delay(
                user_id=teacher_id,
                client_type='android',
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                data=notification_data,
                **notification_dict
            )

        def send_task_expiration_message_web(self, teacher_id, notification_data, notification_dict):
            send_message_to_user.delay(
                user_id=teacher_id,
                client_type='web',
                click_action=self.WEB_CLICK_ACTION,
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )

    class NoteNotification:
        KEY = "NewTask"
        ANDROID_ICON = "ic_notification"
        ANDROID_COLOR = "#27C951"
        ANDROID_NOTIFICATION_SOUND = 'notif.mp3'
        WEB_CLICK_ACTION = "https://web.hamclassy.ir/contents/{id}"
        WEB_ICON = "https://web.hamclassy.ir/assets/images/logo.png"

        def __init__(self, child, note, receivers):
            notification_data = dict(
                key=self.KEY,
                child_id=child.id,
                task_id=note.id,
            )

            notification_dict = dict(
                title="یادداشت جدید برای {}".format(child.first_name),
                body="{user_name} نشان {note_description} را در کلاس {class_caption} دریافت کرد".format(
                    user_name=child.first_name,
                    note_description=note.description,
                    class_caption=note.klass.caption
                ),
            )

            self.send_new_message_android(receivers, notification_data, notification_dict)
            self.send_new_message_web(receivers, notification_data, notification_dict)

        def send_new_message_android(self, receivers, notification_data, notification_dict):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='android',
                # click_action=self.ANDROID_CLICK_ACTION,
                icon=self.ANDROID_ICON,
                color=self.ANDROID_COLOR,
                sound=self.ANDROID_NOTIFICATION_SOUND,
                # tag="NewMessage_" + str(notification_data['conversation_id']),
                data=notification_data,
                **notification_dict
            )

        def send_new_message_web(self, receivers, notification_data, notification_dict, web_click_action=None):
            if len(receivers) == 0:
                return
            send_message_to_users_by_id.delay(
                users_id=[receiver.id for receiver in receivers],
                client_type='web',
                click_action=(web_click_action if web_click_action else self.WEB_CLICK_ACTION),
                icon=self.WEB_ICON,
                data=notification_data,
                **notification_dict
            )
