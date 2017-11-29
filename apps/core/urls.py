from django.conf.urls import url
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.views.generic import TemplateView

urlpatterns = [
    url(
        r'^$', TemplateView.as_view(template_name='home.html'),
        name='home'
    ),
    url(
        r'^login/$', auth_views.login,
        {'template_name': 'login.html'}, name='login'
    ),
    url(
        r'^logout/$', auth_views.logout,
        {'next_page': reverse_lazy('core:home')}, name='logout'
    ),
]
