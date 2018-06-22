from django.contrib.admin.forms import AdminAuthenticationForm

from captcha.fields import CaptchaField


class MyAdminAuthenticationForm(AdminAuthenticationForm):
    captcha = CaptchaField()