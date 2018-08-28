from django.dispatch import receiver

from apps.conversation.models import Conversation, ConversationMembers
from apps.klass.signals import parent_joined_classes


@receiver(parent_joined_classes)
def update_klass_conversation(sender, klass_ids, parent, student, **kwargs):
    if not student or not parent:
        return

    for klass_id in klass_ids:
        conversation = Conversation.objects.get(klass_id=klass_id, student_id=student.id)
        if not conversation.members.filter(id=parent.id).exists():
            ConversationMembers.objects.create(
                conversation=conversation,
                user=parent,
                unread_count=conversation.messages.filter(is_system_message=False).count()
            )
