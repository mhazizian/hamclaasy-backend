from collections import OrderedDict
from datetime import timedelta

from django.shortcuts import render
from django.utils import timezone
from django.contrib.admin import AdminSite
from django.conf.urls import url
from django.urls import reverse

from apps.user.models import User

yesterday = timezone.now() - timedelta(hours=24)
last_week = timezone.now() - timedelta(days=7)
last_two_week = timezone.now() - timedelta(days=14)
last_month = timezone.now() - timedelta(days=30)


class MyAdminSite(AdminSite):
    site_title = "مدیریت همکلاسی"
    site_header = "مدیریت وبگاه هم‌کلاسی"

    def get_urls(self):
        urls = super(MyAdminSite, self).get_urls()
        my_urls = [
            url(r'^report/user/$', self.admin_view(self.user_report), name="user_report"),
        ]
        return my_urls + urls

    def get_app_list(self, request):
        app_list = super(MyAdminSite, self).get_app_list(request)
        # a = 1
        app_list.append(
            {
                "name": "آمارهای سایت همکلاسی",
                "app_label": "report",
                "app_url": "#",
                "has_module_perms": True,
                "models": [
                    {
                        "name": "گزارش کاربران",
                        "object_name": "گزارش کاربران",
                        "admin_url": reverse('admin:user_report'),
                        "perms": {'add': True, 'change': True, "delete": True}
                    },

                ]
            }
        )
        return app_list

    def user_report(self, request):
        context = OrderedDict(
            self.each_context(request),
            title=self.index_title,
            total=OrderedDict({
                "تعداد کل کاربران": User.objects.all().count(),
                "تعداد معلم ها": User.objects.filter(is_teacher=True).count(),
                "تعداد اولیا": User.objects.filter(is_parent=True).count(),
                "تعداد دانش آموزان": User.objects.filter(is_student=True).count(),
            }),

            new_user=OrderedDict({
                "کاربران افزوده شده در هفته اخیر": OrderedDict({
                    "تعداد کل کاربران": User.objects.filter(create_date__gt=last_week).count(),
                    "تعداد معلم ها": User.objects.filter(is_teacher=True, create_date__gt=last_week).count(),
                    "تعداد اولیا": User.objects.filter(is_parent=True, create_date__gt=last_week).count(),
                    "تعداد دانش آموزان": User.objects.filter(is_student=True, create_date__gt=last_week).count(),
                }),
                "کاربران افزوده شده در دو هفته اخیر": OrderedDict({
                    "تعداد کل کاربران": User.objects.filter(create_date__gt=last_two_week).count(),
                    "تعداد معلم ها": User.objects.filter(is_teacher=True, create_date__gt=last_two_week).count(),
                    "تعداد اولیا": User.objects.filter(is_parent=True, create_date__gt=last_two_week).count(),
                    "تعداد دانش آموزان": User.objects.filter(is_student=True, create_date__gt=last_two_week).count(),
                }),
                "کاربران افزوده شده در ماه اخیر": OrderedDict({
                    "تعداد کل کاربران": User.objects.filter(create_date__gt=last_month).count(),
                    "تعداد معلم ها": User.objects.filter(is_teacher=True, create_date__gt=last_month).count(),
                    "تعداد اولیا": User.objects.filter(is_parent=True, create_date__gt=last_month).count(),
                    "تعداد دانش آموزان": User.objects.filter(is_student=True, create_date__gt=last_month).count(),
                }),
            }),
        )
        return render(request, 'my_admin/user_report.html', context=context)


admin_site = MyAdminSite()
