from django.conf.urls import url, include
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from rest_framework import routers


admin.site.site_header = 'مدیریت سایت'
admin.site.index_title = 'داشبورد'
admin.site.site_title = 'مدیریت سایت'

router = routers.DefaultRouter()

urlpatterns = [
    url(
        r'^$', TemplateView.as_view(template_name='home.html'),
        name='home'
    ),
    url(
        r'^accounts/login/$', auth_views.login,
        {'template_name': 'login.html'}, name='login'
    ),
    url(
        r'^accounts/logout/$', auth_views.logout,
        {'next_page': reverse_lazy('home')}, name='logout'
    ),

    url(r'^admin/', admin.site.urls),

    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    url(r'^o/', include('oauth2_provider.urls', namespace='oauth2_provider')),

    url(r'^user/', include('user.urls', namespace='user')),
]
