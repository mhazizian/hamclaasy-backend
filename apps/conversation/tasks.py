from celery import shared_task
from django.db import transaction
from django.db.models import F
from django.utils import timezone


@shared_task
def announce_new_message_to_members(conversation_id, sender_id):
    # system messages will not be announced to users.

    from apps.conversation.models import ConversationMembers, Conversation
    ConversationMembers.objects \
        .filter(conversation_id=conversation_id) \
        .exclude(user_id=sender_id) \
        .update(unread_count=F('unread_count') + 1)

    sender_conversation_membership = ConversationMembers.objects.filter(conversation_id=conversation_id,
                                                                        user_id=sender_id)
    sender_unread_count = sender_conversation_membership.first().unread_count

    sender_conversation_membership.update(unread_count=0, last_seen_date=timezone.now())

    conversation = Conversation.objects.get(id=conversation_id)
    if conversation.student.mother_id != sender_id:
        conversation.student.new_message_count_for_mother += 1
    else:
        conversation.student.new_message_count_for_mother -= sender_unread_count

    if conversation.student.father_id != sender_id:
        conversation.student.new_message_count_for_father += 1
    else:
        conversation.student.new_message_count_for_father -= sender_unread_count

    conversation.student.save()

    if conversation.klass.owner_id != sender_id:
        conversation.klass.new_message_count += 1
    else:
        conversation.klass.new_message_count -= sender_unread_count

    conversation.klass.save()


@shared_task
def see_conversation(user_id, conversation_id):
    from apps.conversation.models import ConversationMembers
    from apps.klass.models import Class
    from apps.user.models import User

    skip_see = False

    with transaction.atomic():
        participant_detail = ConversationMembers.objects\
            .select_for_update()\
            .get(conversation_id=conversation_id, user_id=user_id)

        user_unread_count = participant_detail.unread_count
        if user_unread_count == 0:
            skip_see = True
        else:
            participant_detail.unread_count = 0
            participant_detail.last_seen_date = timezone.now()
            participant_detail.save()

    if skip_see:
        return

    conversation = participant_detail.conversation

    with transaction.atomic():
        student = User.objects.select_for_update().get(id=conversation.student_id)
        klass = Class.objects.select_for_update().get(id=conversation.klass_id)

        if student.mother and student.mother_id == user_id:
            student.new_message_count_for_mother -= user_unread_count
            student.save()

            conversation.mother_last_seen_date = timezone.now()
            conversation.save()

        elif student.father and student.father_id == user_id:
            student.new_message_count_for_father -= user_unread_count
            student.save()

            conversation.father_last_seen_date = timezone.now()
            conversation.save()

        if klass.owner_id == user_id:
            klass.new_message_count -= user_unread_count
            klass.save()
