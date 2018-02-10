import json
from collections import OrderedDict
from datetime import timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils import timezone

from apps.user.models import User

yesterday = timezone.now() - timedelta(hours=24)
last_week = timezone.now() - timedelta(days=7)
last_two_week = timezone.now() - timedelta(days=14)
last_month = timezone.now() - timedelta(days=30)


@staff_member_required
def user_report(request):
    context = OrderedDict(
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
