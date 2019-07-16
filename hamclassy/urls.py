from django.conf.urls import url, include
from django.contrib import admin
from rest_framework import routers

from utils.common import GlobalConfig

router = routers.DefaultRouter()
from apps.my_admin.admin import admin_site

urlpatterns = [
    url(r'^admin/', admin_site.urls),
    url(r'^captcha/', include('captcha.urls')),

    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    url(r'^o/', include('oauth2_provider.urls', namespace='oauth2_provider')),

    url(r'^', include('apps.core.urls', namespace='core')),
    url(r'^api/files/', include('apps.file.urls', namespace='file')),
    url(r'^api/users/', include('apps.user.urls', namespace='user')),
    url(r'^api/classes/', include('apps.klass.urls', namespace='klass')),
    url(r'^api/posts/', include('apps.post.urls', namespace='post')),
    url(r'^api/groups/', include('apps.group.urls', namespace='group')),
    url(r'^api/badges/', include('apps.badge.urls', namespace='badge')),
    url(r'^api/notifications/', include('apps.notification.urls', namespace='notification')),
    url(r'^api/conversations/', include('apps.conversation.urls', namespace='conversation')),
    url(r'^api/contents/', include('apps.content.urls', namespace='content')),
    url(r'^api/schools/', include('apps.school.urls', namespace='school')),
    url(r'^api/notes/', include('apps.note.urls', namespace='note')),
    url(r'^api/tasks/', include('apps.tasks.urls', namespace='task')),
]

GlobalConfig()
