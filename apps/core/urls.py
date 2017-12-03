from django.conf.urls import url
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.views.generic import TemplateView

from .views import ConsumerView, ConsumerExchangeView, ConsumerDoneView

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

    # consumer logic
    url(
        regex=r'^consumer/$',
        view=ConsumerView.as_view(),
        name="consumer"
    ),
    url(
        regex=r'^consumer/exchange/',
        view=ConsumerExchangeView.as_view(),
        name='consumer-exchange'
    ),
    url(
        regex=r'^consumer/done/',
        view=ConsumerDoneView.as_view(),
        name='consumer-done'
    ),
    url(
        regex=r'^consumer/client/',
        view=TemplateView.as_view(template_name='example/consumer-client.html'),
        name='consumer-client'
    ),

]
