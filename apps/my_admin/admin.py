from collections import OrderedDict
from datetime import timedelta

from django.db.models import Count
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.admin import AdminSite
from django.contrib import messages
from django.conf.urls import url
from django.urls import reverse
from django.utils.safestring import mark_safe
from oauth2_provider.admin import ApplicationAdmin, GrantAdmin, RefreshTokenAdmin, AccessTokenAdmin

from apps.klass.models import Class, ClassStudentMembership, GRADE_CHOICES, GENDER_CHOICES
from apps.my_admin.forms import MyAdminAuthenticationForm
from apps.post.models import Post
from apps.user.models import User
from apps.notification.models import MulticastNotification
from apps.notification.apps import NotificationConfig
from apps.file.apps import FileConfig

from django.contrib.auth.models import Permission, Group
from oauth2_provider.models import AccessToken, RefreshToken, Application, Grant

from utils.backtory import upload_files
from utils.common import save_public_file_to_media

yesterday = timezone.now() - timedelta(hours=24)
last_week = timezone.now() - timedelta(days=7)
last_two_week = timezone.now() - timedelta(days=14)
last_month = timezone.now() - timedelta(days=30)


class MyAdminSite(AdminSite):
    site_title = "مدیریت هم‌کلاسی"
    site_header = "مدیریت وبگاه هم‌کلاسی"
    login_form = MyAdminAuthenticationForm
    login_template = 'my_admin/login.html'

    def get_urls(self):
        urls = super(MyAdminSite, self).get_urls()
        my_urls = [
            url(r'^report/user/$', self.admin_view(self.user_report), name="user_report"),
            url(r'^report/class/$', self.admin_view(self.class_report), name="class_report"),
            url(r'^report/post/$', self.admin_view(self.post_report), name="post_report"),
            url(r'^notification/send-multicast-notification/$',
                self.admin_view(self.send_multicast_notification_view),
                name="send-multicast-notification"),
            url(r'^file/upload-public-file/$',
                self.admin_view(self.upload_public_file_view),
                name="upload-public-file"),
        ]
        return my_urls + urls

    def get_app_list(self, request):
        app_list = super(MyAdminSite, self).get_app_list(request)

        for app in app_list:
            if app['app_label'] == NotificationConfig.label:
                app['models'].append(
                    {
                        "name": "ارسال اعلانات گروهی",
                        "object_name": "ارسال اعلانات گروهی",
                        "admin_url": reverse('admin:send-multicast-notification'),
                        "perms": {'add': True, 'change': False, "delete": False}
                    }
                )
            elif app['app_label'] == FileConfig.label:
                app['models'].append(
                    {
                        "name": "ارسال فایل عمومی",
                        "object_name": "ارسال فایل عمومی",
                        "admin_url": reverse('admin:upload-public-file'),
                        "perms": {'add': True, 'change': False, "delete": False}
                    }
                )

        if request.user.is_superuser or request.user.username == "admin_report":
            app_list.append(
                {
                    "name": "آمارهای سایت هم کلاسی",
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
                ("معلمینی که حداقل یک کلاس ساخته اند", Class.objects.filter(is_test_class=False).values('owner_id').annotate(count=Count('owner_id')).count()),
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
                ("تعداد کل کلاس ها", Class.objects.filter(is_test_class=False).count()),
                ("مجموع جمعیت دانش‌آموزان در کلاس", ClassStudentMembership.objects.all().count()),
            ]),

            new_class=OrderedDict([
                ("در هفته اخیر", Class.objects.filter(create_date__gt=last_week, is_test_class=False).count()),
                ("در دو هفته اخیر", Class.objects.filter(create_date__gt=last_two_week, is_test_class=False).count()),
                ("در ماه اخیر", Class.objects.filter(create_date__gt=last_month, is_test_class=False).count()),
            ]),

            active_class=OrderedDict([
                ("تعداد کلاس ها با بیش از ۵ مطلب", Class.objects.annotate(count=Count('published_post')).filter(
                    count__gt=5, is_test_class=False).count()),
                ("تعداد کلاس ها با بیش از ۶ دانش‌آموز", Class.objects.annotate(count=Count('published_post')).filter(
                    count__gt=6, is_test_class=False).count()),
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

    def send_multicast_notification_view(self, request):
        if request.method == "GET":
            context = OrderedDict(
                self.each_context(request),
                title=self.index_title,
                grade_choices=GRADE_CHOICES,
                gender_choices=GENDER_CHOICES
            )
            return render(
                request,
                'my_admin/send_multicast_notifications.html',
                context=context
            )

        if request.method == "POST":
            query_filter = dict(
                all=(request.POST.get('users', 'else') == 'all'),
                contacts=dict(
                    type=request.POST.get('contacts_type', 'all'),
                    gender__male='contacts_male' in request.POST,
                    gender__female='contacts_female' in request.POST,
                ),
                classes=dict(
                    grade=request.POST.get('classes_grade', None),
                    gender=request.POST.get('classes_gender', None),
                ), school=dict(
                    name=request.POST.get('school_name', '')
                )
            )

            mcn = MulticastNotification.create(
                creator=request.user,
                title=request.POST['title'],
                body=request.POST['body'],
                query_filter=query_filter
            )
            mcn.send_notification()

            return redirect('/admin/notification/multicastnotification/{}/change/'.format(mcn.id))

    def upload_public_file_view(self, request):
        context = OrderedDict(
            self.each_context(request),
            title=self.index_title,
        )

        if request.method == "POST":
            if not request.FILES:
                messages.add_message(request, messages.WARNING, 'هیچ فایلی ارسال نشد')
            else:
                file_obj = save_public_file_to_media(request)
                response = upload_files([file_obj], is_public=True)
                messages.add_message(request, messages.INFO,
                                     mark_safe(
                                         'فایل با موفقیت ارسال شد.<br/> کد فایل {uuid} <br/>لینک فایل: {link}'.format(
                                             uuid=file_obj.uuid,
                                             link=file_obj.link,
                                         )))

        return render(request,
                      'my_admin/upload_public_file.html',
                      context=context)


admin_site = MyAdminSite()

# django_admin app
admin_site.register(Group)
admin_site.register(Permission)


# # oauth2_provider app
class MyAccessTokenAdmin(AccessTokenAdmin):
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'token']


class MyRefreshTokenAdmin(RefreshTokenAdmin):
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'token']


admin_site.register(Application, ApplicationAdmin)
admin_site.register(Grant, GrantAdmin)
admin_site.register(AccessToken, MyAccessTokenAdmin)
admin_site.register(RefreshToken, MyRefreshTokenAdmin)
