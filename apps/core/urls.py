from django.conf.urls import url
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

from .views import LoginView, ProfileView

urlpatterns = [
    url(r'^$', LoginView.as_view(), name="login"),
    url(r'^logout/$', auth_views.logout, {'next_page': reverse_lazy('core:login')},
        name='logout'),
    url(r'^profile/$', ProfileView.as_view(), name="profile"),
]
