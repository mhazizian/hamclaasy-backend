from collections import OrderedDict
from datetime import timedelta

from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone
from django.contrib.admin import AdminSite
from django.conf.urls import url
from django.urls import reverse

from apps.klass.models import Class, ClassStudentMembership
from apps.post.models import Post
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
            url(r'^report/class/$', self.admin_view(self.class_report), name="class_report"),
            url(r'^report/post/$', self.admin_view(self.post_report), name="post_report"),
        ]
        return my_urls + urls

    def get_app_list(self, request):
        app_list = super(MyAdminSite, self).get_app_list(request)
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
                        "perms": {'add': False, 'change': False, "delete": False}
                    },
                    {
                        "name": "گزارش کلاس ها",
                        "object_name": "گزارش کلاس ها",
                        "admin_url": reverse('admin:class_report'),
                        "perms": {'add': False, 'change': False, "delete": False}
                    },
                    {
                        "name": "گزارش مطالب",
                        "object_name": "گزارش مطالب",
                        "admin_url": reverse('admin:post_report'),
                        "perms": {'add': False, 'change': False, "delete": False}
                    },

                ]
            }
        )
        return app_list

    def user_report(self, request):
        context = OrderedDict(
            self.each_context(request),
            title=self.index_title,

            total=OrderedDict([
                ("تعداد کل کاربران", User.objects.all().count()),
                ("تعداد معلم ها", User.objects.filter(is_teacher=True).count()),
                ("تعداد اولیا", User.objects.filter(is_parent=True).count()),
                ("تعداد دانش آموزان", User.objects.filter(is_student=True).count()),
                ("تعداد مشترک بین نقش های معلم و اولیا", User.objects.filter(is_parent=True, is_teacher=True).count()),
            ]),

            new_user=OrderedDict([
                ("کاربران افزوده شده در هفته اخیر", OrderedDict([
                    ("تعداد کل کاربران", User.objects.filter(create_date__gt=last_week).count()),
                    ("تعداد معلم ها", User.objects.filter(is_teacher=True, create_date__gt=last_week).count()),
                    ("تعداد اولیا", User.objects.filter(is_parent=True, create_date__gt=last_week).count()),
                    ("تعداد دانش آموزان", User.objects.filter(is_student=True, create_date__gt=last_week).count()),
                ])),
                ("کاربران افزوده شده در دو هفته اخیر", OrderedDict([
                    ("تعداد کل کاربران", User.objects.filter(create_date__gt=last_two_week).count()),
                    ("تعداد معلم ها", User.objects.filter(is_teacher=True, create_date__gt=last_two_week).count()),
                    ("تعداد اولیا", User.objects.filter(is_parent=True, create_date__gt=last_two_week).count()),
                    ("تعداد دانش آموزان", User.objects.filter(is_student=True, create_date__gt=last_two_week).count()),
                ])),
                ("کاربران افزوده شده در ماه اخیر", OrderedDict([
                    ("تعداد کل کاربران", User.objects.filter(create_date__gt=last_month).count()),
                    ("تعداد معلم ها", User.objects.filter(is_teacher=True, create_date__gt=last_month).count()),
                    ("تعداد اولیا", User.objects.filter(is_parent=True, create_date__gt=last_month).count()),
                    ("تعداد دانش آموزان", User.objects.filter(is_student=True, create_date__gt=last_month).count()),
                ])),
            ]),
        )
        return render(request, 'my_admin/user_report.html', context=context)

    def class_report(self, request):
        context = OrderedDict(
            self.each_context(request),
            title=self.index_title,

            total=OrderedDict([
                ("تعداد کل کلاس ها", Class.objects.all().count()),
                ("مجموع جمعیت دانش‌آموزان در کلاس", ClassStudentMembership.objects.all().count()),
            ]),

            new_class=OrderedDict([
                ("در هفته اخیر", Class.objects.filter(create_date__gt=last_week).count()),
                ("در دو هفته اخیر", Class.objects.filter(create_date__gt=last_two_week).count()),
                ("در ماه اخیر", Class.objects.filter(create_date__gt=last_month).count()),
            ]),

            active_class=OrderedDict([
                ("تعداد کلاس ها با بیش از ۵ مطلب", Class.objects.annotate(count=Count('posts')).filter(
                    count__gt=5).count()),
                ("تعداد کلاس ها با بیش از ۶ دانش‌آموز", Class.objects.annotate(count=Count('posts')).filter(
                    count__gt=6).count()),
            ])
        )

        return render(request, 'my_admin/class_report.html', context=context)

    def post_report(self, request):
        context = OrderedDict(
            self.each_context(request),
            title=self.index_title,

            total=OrderedDict([
                ("تعداد کل مطالب نشر یافته", Post.objects.all().count()),
                ("تعداد داستان های  نشر یافته", Post.objects.filter(type='S').count()),
                ("تعداد پوشه های  نشر یافته", Post.objects.filter(type='A').count()),
            ]),

            new_post=OrderedDict([
                ("کل مطالب", OrderedDict([
                    ("هفته اخیر", Post.objects.filter(create_date__gt=last_week).count()),
                    ("دو هفته اخیر", Post.objects.filter(create_date__gt=last_two_week).count()),
                    ("ماه اخیر", Post.objects.filter(create_date__gt=last_month).count()),
                ])),
                ("داستان ها", OrderedDict([
                    ("هفته اخیر", Post.objects.filter(type='S', create_date__gt=last_week).count()),
                    ("دو هفته اخیر", Post.objects.filter(type='S', create_date__gt=last_two_week).count()),
                    ("ماه اخیر", Post.objects.filter(type='S', create_date__gt=last_month).count()),
                ])),
                ("پوشه ها", OrderedDict([
                    ("هفته اخیر", Post.objects.filter(type='A', create_date__gt=last_week).count()),
                    ("دو هفته اخیر", Post.objects.filter(type='A', create_date__gt=last_two_week).count()),
                    ("ماه اخیر", Post.objects.filter(type='A', create_date__gt=last_month).count()),
                ])),
            ]),

        )

        return render(request, 'my_admin/post_report.html', context=context)


admin_site = MyAdminSite()

from django.contrib.auth.models import Permission, Group
from oauth2_provider.models import AccessToken, RefreshToken, Application, Grant
from fcm_django.models import FCMDevice

# django_admin app
admin_site.register(Group)
admin_site.register(Permission)

# oauth2_provider app
admin_site.register(AccessToken)
admin_site.register(RefreshToken)
admin_site.register(Application)
admin_site.register(Grant)

# fcm_django app
admin_site.register(FCMDevice)
