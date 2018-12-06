from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django.db import models
from django.db.models import F, Case, When, Value, Count, Sum, DateTimeField
from django.db.models.functions import Trunc
from django.forms import TextInput, Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from apps.post.models import Post
from apps.user.managers import hash_password
from apps.user.models.user import UserStatistics
from .models import User, ActivationCode, MobileResetCode, UserInvitations


class CommonNameFilter(SimpleListFilter):
    title = 'حذف کاربران با نام های پرکاربرد'
    parameter_name = 'CommonNameFilter'
    common_names = [
        'مهدی', 'مریم', 'سارا', 'مبینا', 'حسن', 'حسین', 'رضا', 'علیرضا', 'امیر', 'محمدرضا',
        'محمد رضا', 'زینب', 'علیرضا', 'رضا', 'محمد', 'زهرا', 'فاطمه', 'محمدحسین', 'محمد حسین', 'ابوالفضل',
        'ریحانه', 'محدثه', 'نرگس', 'معصومه', 'علی', 'ستایش', 'مهسا', 'نازنین',
        'عسل', '', 'مهدیه', 'محمد مهدی', 'محمدمهدی', 'محسن', 'کوثر'
    ]

    def lookups(self, request, model_admin):
        return [
            ('T', 'بله'),
            ('F', 'خیر')
        ]

    def queryset(self, request, queryset):
        if self.value():
            if self.value() == 'T':
                return queryset.exclude(
                    first_name__in=self.common_names
                )
            if self.value() == 'F':
                return queryset.filter(
                    first_name__in=self.common_names
                )


class ClassCountFilter(SimpleListFilter):
    title = 'تعداد کلاس'
    parameter_name = 'class_count'

    def lookups(self, request, model_admin):
        return (
            ('more than 6', 'بیشتر از ۶ کلاس'),
            ('between 3 and 6', 'بین ۳ تا ۶ کلاس'),
            ('less than 3', 'کمتر از ۳ کلاس'),
        )

    def queryset(self, request, queryset):
        applied_filter = {
            None: {},
            'more than 6': {'klass_count__gt': 6},
            'between 3 and 6': {'klass_count__gte': 3, 'klass_count__lte': 6},
            'less than 3': {'klass_count__lt': 3},
        }
        return queryset.filter(**applied_filter[self.value()])


class PostCountFilter(SimpleListFilter):
    title = 'تعداد پست'
    parameter_name = 'post_count'

    def lookups(self, request, model_admin):
        return (
            ('more than 9', 'بیشتر از ۹ پست'),
            ('between 3 and 9', 'بین ۳ تا ۹ پست'),
            ('less than 3', 'کمتر از ۳ پست'),
        )

    def queryset(self, request, queryset):
        applied_filter = {
            None: {},
            'more than 9': {'post_count__gt': 9},
            'between 3 and 9': {'post_count__gte': 3, 'post_count__lte': 9},
            'less than 3': {'post_count__lt': 3},
        }
        return queryset.filter(**applied_filter[self.value()])


class MessageCountFilter(SimpleListFilter):
    title = 'تعداد پیام'
    parameter_name = 'message_count'

    def lookups(self, request, model_admin):
        return (
            ('more than 5000', 'بیشتر از ۵۰۰۰ پیام'),
            ('between 1000 and 5000', 'بین ۱۰۰۰ تا ۵۰۰۰ پیام'),
            ('less than 1000', 'کمتر از ۱۰۰۰ پیام'),
        )

    def queryset(self, request, queryset):
        applied_filter = {
            None: {},
            'more than 5000': {'message_count__gt': 5000},
            'between 1000 and 5000': {'message_count__gte': 1000, 'message_count__lte': 5000},
            'less than 1000': {'message_count__lt': 1000},
        }
        return queryset.filter(**applied_filter[self.value()])


class LikeCountFilter(SimpleListFilter):
    title = 'تعداد لایک'
    parameter_name = 'like_count'

    def lookups(self, request, model_admin):
        return (
            ('more than 1500', 'بیشتر از ۱۵۰۰ لایک'),
            ('between 500 and 1500', 'بین ۵۰۰ تا ۱۵۰۰ لایک'),
            ('less than 500', 'کمتر از ۵۰۰ لایک'),
        )

    def queryset(self, request, queryset):
        applied_filter = {
            None: {},
            'more than 1500': {'like_count__gt': 1500},
            'between 500 and 1500': {'like_count__gte': 500, 'like_count__lte': 1500},
            'less than 500': {'like_count__lt': 500},
        }
        return queryset.filter(**applied_filter[self.value()])


class UserChartFilter(SimpleListFilter):
    title = 'بازه‌ی زمانی'
    parameter_name = 'UserChart'

    def lookups(self, request, model_admin):
        return (
            ('year', 'سال'),
            ('month', 'ماه'),
            ('week', 'هفته'),
            ('day', 'روز')

        )

    def choices(self, changelist):
        for lookup, title in self.lookup_choices:
            yield {
                'selected': self.value() == str(lookup),
                'query_string': changelist.get_query_string({self.parameter_name: lookup}),
                'display': title,
            }

    def queryset(self, request, queryset):
        UserSummeryAdmin.period = self.value()
        return queryset


def klass_list_to_html(class_queryset):
    s = ""
    for klass in class_queryset:
        s += '<li style="list-style-type: square;">' \
             '<a href="/admin/klass/class/{id}/change/"> {caption}</a> ' \
             'Student_count: {student_count}' \
             '</li>'.format(
            id=str(klass.id),
            caption=klass.caption,
            student_count=klass.students_count,
        )

    if s == "":
        return "بدون کلاس"

    return format_html(
        '<ul>' + s + '</ul>'
    )


def conversation_list_to_html(conversations):
    s = ""
    for conversation in conversations:
        s += '<li style="list-style-type: square;">' \
             '<a href="/admin/conversation/conversation/{id}/change/"> {caption}</a> ' \
             'message_count : {message_count}' \
             '</li>'.format(
            id=str(conversation.id),
            caption=str(conversation),
            message_count=conversation.messages.count(),
        )

    if s == "":
        return "بدون مکالمه"

    return format_html(
        '<ul>' + s + '</ul>'
    )


class UserAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = ['username', 'first_name', 'last_name']

    list_display = ('detail_link', 'username', 'first_name', 'gender', 'last_name',
                    'is_student', 'create_date', 'last_login', 'klass_count', 'post_count',
                    'message_count', 'like_count',)

    raw_id_fields = ('mother', 'father',)
    actions = ['toggle_gender', ]

    list_filter = ('is_parent', 'is_teacher', ClassCountFilter, PostCountFilter, MessageCountFilter,
                   LikeCountFilter, 'is_student', 'gender', 'last_login', 'create_date', CommonNameFilter)

    fieldsets = (
        (None, {
            'fields': (
                'username', 'first_name', 'last_name',
                'gender', 'mobile', 'create_date', 'last_login',
                'is_teacher', 'is_parent', 'is_student', 'image_view',
            )
        }),
        ('Parent', {
            'classes': ('collapse',),
            'fields': ('childes_info', 'parent_conversation',),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان اولیا</h3>',
        }),
        ('Teacher', {
            'classes': ('collapse',),
            'fields': ('created_classes', 'teacher_conversation',),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان معلم</h3>',
        }),
        ('Student', {
            'classes': ('collapse',),
            'fields': ('joined_classes', 'mother', 'father', 'conversations',),
            'description': '<h3>اطلاعات مرتبط با این کاربر به عنوان دانش‌آموز</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'id', 'is_active', 'is_staff', 'is_superuser',
                'has_new_password', 'password', 'groups', 'image', 'user_permissions', 'email',
                'new_story_count_for_mother', 'new_story_count_for_father',
                'new_announcement_count_for_mother', 'new_announcement_count_for_father',
                'new_message_count_for_mother', 'new_message_count_for_father', 'new_content_count',
                'user_guide_seen_state', 'friend_invite_code', 'score',
            ),
        }),
    )
    readonly_fields = (
        'image_view', 'childes_info', 'id', 'created_classes',
        'joined_classes', 'teacher_conversation', 'parent_conversation',
        'create_date', 'last_login', 'conversations'
    )

    formfield_overrides = {
        models.CharField: {'widget': TextInput(attrs={'size': '30'})},
    }

    def get_queryset(self, request):
        qs = super(UserAdmin, self).get_queryset(request)
        return qs

    def save_model(self, request, obj, form, change):
        if obj and obj.id and ('password' in form.changed_data):
            form.instance.password = hash_password(obj.create_date, form.instance.password)
            form.instance.has_new_password = True

        super().save_model(request, obj, form, change)

    def toggle_gender(self, request, queryset):
        num = queryset.update(gender=Case(
            When(gender='F', then=Value('M')),
            When(gender='M', then=Value('F')),
            default=None
        ))
        self.message_user(request, "successfully toggled %s user." % num)

    toggle_gender.short_description = "جنسیت افراد انتخاب شده را تغییر بده"

    def id(self, obj):
        return str(obj.id)

    def image_view(self, obj):
        return format_html(
            '<img src="{}">',
            obj.image.link,
        )

    def childes_info(self, obj):
        s = ""
        for child in obj.childes.all():
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/user/user/{id}/change/"> {first_name} {last_name} &#09; </a>' \
                 '<b>Class Count</b> :{class_count}' \
                 '</li>'.format(
                id=str(child.id),
                first_name=child.first_name,
                last_name=child.last_name,
                class_count=str(child.joined_classes.count())
            )
        if s == "":
            return "بدون فرزند"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def teacher_conversation(self, obj):
        s = ""
        for conversation in obj.conversations_as_teacher.all().order_by('-last_message_time'):
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/conversation/conversation/{}/change/">مشاهده مکالمه(تعداد پیام ها :{})</a>' \
                 '</li>'.format(
                str(conversation.id),
                conversation.messages.count()
            )
        if s == "":
            return "بدون مکالمه"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def parent_conversation(self, obj):
        s = ""
        for conversation in obj.conversations_as_parent.all().order_by('-last_message_time'):
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/conversation/conversation/{}/change/">مشاهده مکالمه(تعداد پیام ها :{})</a>' \
                 '</li>'.format(
                str(conversation.id),
                conversation.messages.count()
            )
        if s == "":
            return "بدون مکالمه"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def created_classes(self, obj):
        return klass_list_to_html(obj.owned_classes.all())

    def joined_classes(self, obj):
        return klass_list_to_html(obj.joined_classes.all())

    def conversations(self, obj):
        return conversation_list_to_html(obj.conversations.all())

    def detail_link(self, obj):
        return format_html(u'<a href="/admin/user/user/%s/change/">مشاهده جزئیات</a>' % obj.id)

    def has_change_permission(self, request, obj=None):
        return (
                request.user.is_superuser
                or (
                        request.method in ['GET', 'HEAD']
                        and super().has_change_permission(request, obj)
                )
        )


class UserInvitationsAdmin(admin.ModelAdmin):
    pass


class ActivationCodeAdmin(admin.ModelAdmin):
    search_fields = ['identity', '_code']
    list_display = ('identity', '_code', 'is_used', 'produced_count', 'create_date')


class MobileResetCodeAdmin(admin.ModelAdmin):
    search_fields = ['identity', '_code']
    list_display = ('identity', '_code', 'is_used', 'produced_count', 'create_date')


class UserSummeryAdmin(admin.ModelAdmin):
    change_list_template = '../templates/user/user_summary_change_list.html'
    date_hierarchy = 'create_date'
    period = 'month'

    list_filter = (UserChartFilter,)

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(
            request,
            extra_context=extra_context,
        )

        try:
            qs = response.context_data['cl'].queryset
        except (AttributeError, KeyError):
            return response

        new_qs = qs.values('create_date').order_by('create_date')

        def check_period(t1, t2, period='month'):

            def check_year(t1, t2):
                if t1.year == t2.year:
                    return True
                return False

            def check_month(t1, t2):
                if check_year(t1, t2):
                    if t1.month == t2.month:
                        return True
                return False

            def check_week(t1, t2):
                if (check_year(t1, t2) and
                        check_month(t1, t2)):
                    if t1.isocalendar()[1] == t2.isocalendar()[1]:
                        return True
                return False

            def check_day(t1, t2):
                if (check_year(t1, t2) and
                        check_month(t1, t2)):
                    if t1.day == t2.day:
                        return True
                return False

            periods = {
                'year': check_year(t1, t2),
                'month': check_month(t1, t2),
                'week': check_week(t1, t2),
                'day': check_day(t1, t2),
                None: check_month(t1, t2),
            }

            return periods[period]

        if new_qs.exists():
            date_time = new_qs.first()['create_date']
            summary_over_time = [
                {
                    'date': date_time,
                    'count': 0
                }
            ]
            high = 1
            for obj in new_qs:
                if check_period(obj['create_date'], date_time, period=self.period):
                    summary_over_time[-1]['count'] += 1
                else:
                    if summary_over_time[-1]['count'] > high:
                        high = summary_over_time[-1]['count']
                    date_time = obj['create_date']
                    summary_over_time.append({'date': date_time, 'count': 1})

            if summary_over_time[-1]['count'] > high:
                high = summary_over_time[-1]['count']

            for date in range(0, len(summary_over_time)):
                summary_over_time[date]['pct'] = 100 * summary_over_time[date]['count'] / high
        response.context_data['summary_over_time'] = summary_over_time

        return response


admin_site.register(User, UserAdmin)
admin_site.register(UserInvitations, UserInvitationsAdmin)
admin_site.register(ActivationCode, ActivationCodeAdmin)
admin_site.register(MobileResetCode, MobileResetCodeAdmin)
admin_site.register(UserStatistics, UserSummeryAdmin)
