import json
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
    context = dict(
        total=dict(
            user_count=str(User.objects.all().count()),
            teacher_count=str(User.objects.filter(is_teacher=True).count()),
            parent_count=str(User.objects.filter(is_parent=True).count()),
            student_count=str(User.objects.filter(is_student=True).count()),
            student_with_class_count=str(
                User.objects.filter(is_student=True, classstudentmembership__isnull=False).count()),
        ),
        new_user=dict(
            last_week=dict(
                user_count=str(User.objects.filter(create_date__gt=last_week).count()),
                teacher_count=str(User.objects.filter(is_teacher=True, create_date__gt=last_week).count()),
                parent_count=str(User.objects.filter(is_parent=True, create_date__gt=last_week).count()),
                student_count=str(User.objects.filter(is_student=True, create_date__gt=last_week).count())
            ),
            last_two_week=dict(
                user_count=str(User.objects.filter(create_date__gt=last_two_week).count()),
                teacher_count=str(User.objects.filter(is_teacher=True, create_date__gt=last_two_week).count()),
                parent_count=str(User.objects.filter(is_parent=True, create_date__gt=last_two_week).count()),
                student_count=str(User.objects.filter(is_student=True, create_date__gt=last_two_week).count())
            ),
            last_month=dict(
                user_count=str(User.objects.filter(create_date__gt=last_month).count()),
                teacher_count=str(User.objects.filter(is_teacher=True, create_date__gt=last_month).count()),
                parent_count=str(User.objects.filter(is_parent=True, create_date__gt=last_month).count()),
                student_count=str(User.objects.filter(is_student=True, create_date__gt=last_month).count())
            ),
        ),


    )

    # return HttpResponse(json.dumps(context, indent=4))
    # return render(request, 'my_admin/user_report.html', context=context)
    return HttpResponse('<pre>' + json.dumps(context, indent=4) + '</pre>')
