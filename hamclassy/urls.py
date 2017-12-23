from django.conf.urls import url, include
from django.contrib import admin
from rest_framework import routers

admin.site.site_header = 'مدیریت سایت'
admin.site.index_title = 'داشبورد'
admin.site.site_title = 'مدیریت سایت'

router = routers.DefaultRouter()

urlpatterns = [
    url(r'^admin/', admin.site.urls),

    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    url(r'^api/oauth/', include('oauth2_provider.urls', namespace='oauth2_provider')),

    url(r'^', include('apps.core.urls', namespace='core')),
    url(r'^api/users/', include('apps.user.urls', namespace='user')),
    url(r'^api/classes/', include('apps.klass.urls', namespace='klass')),
    url(r'^api/posts/', include('apps.post.urls', namespace='post')),
    url(r'^api/group/', include('apps.group.urls', namespace='group')),
]
