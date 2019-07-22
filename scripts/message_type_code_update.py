from apps.conversation.models import Message

AUDIO_TYPES = ('audio/mpeg',)
IMAGE_TYPES = ('image/jpeg', 'image/png', 'image/bmp', 'image/gif')
VIDEO_TYPES = ('video/mp4',)


def run():
    messages = Message.objects.all()

    for m in messages:
        if not m.type_code:
            if m.file:
                if 'MIMEType' in m.file.meta:
                    mimetype = m.file.meta['MIMEType']
                    if mimetype in AUDIO_TYPES:
                        m.type_code = 3
                        print(3)
                    if mimetype in IMAGE_TYPES:
                        m.type_code = 4
                        print(4)
                    if mimetype in VIDEO_TYPES:
                        m.type_code = 5
                        print(5)
                else:
                    m.type_code = 6
                    print(6)
            else:
                if m.is_system_message:
                    m.type_code = 0
                    print(0)
                else:
                    m.type_code = 1
                    print(1)
            m.save()
