from django.conf.urls import url
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

from .views import LoginView, ProfileView, FileView, InitialView

urlpatterns = [
    url(r'^$', LoginView.as_view(), name="login"),
    url(r'^logout/$', auth_views.logout, {'next_page': reverse_lazy('core:login')},
        name='logout'),
    url(r'^profile/$', ProfileView.as_view(), name="profile"),

    url(r'^api/files/$', FileView.as_view(), name="files"),
    url(r'^api/init/$', InitialView.as_view(), name="initial"),
]
