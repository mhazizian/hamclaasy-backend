from django.contrib.admin import SimpleListFilter
from django.db import models
from django.db.models import Count
from django.forms import TextInput, Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from .models import Post, PostUserActivity, PostStatistics
from django.contrib import admin


# Register your models here.


class PostChartFilter(SimpleListFilter):
    title = 'بازه‌ی زمانی'
    parameter_name = 'PostChart'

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
        PostSummeryAdmin.period = self.value()
        return queryset


class PostAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = [
        'writer__username', 'writer__first_name', 'writer__last_name',
        'klass__title', 'klass__school_name', 'description'
    ]
    list_display = ('type', 'title', 'writer', 'klass', 'create_date', 'like_count', 'seen_count')
    list_filter = ('create_date', 'type',)
    raw_id_fields = ('writer', 'klass',)

    fieldsets = (
        (None, {
            'fields': (
                'type', 'title', 'description', 'create_date',
                'like_count', 'seen_count', 'post_class', 'post_writer'
            )
        }),
        ('Files', {
            'classes': ('collapse',),
            'fields': ('files_link',),
            'description': '<h3>پرونده های بارگذاری شده برای این مطلب:</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'writer', 'klass', 'files', 'id'
            ),
        }),
    )

    readonly_fields = ('seen_count', 'like_count', 'id', 'files_link', 'post_class', 'post_writer')

    formfield_overrides = {
        models.CharField: {'widget': Textarea(attrs={'rows': 1, 'cols': 30})},
    }

    def get_queryset(self, request):
        qs = super(PostAdmin, self).get_queryset(request)
        return qs.annotate(seen_cnt=Count('users', distinct=True))

    def get_form(self, request, obj=None, **kwargs):
        form = super(PostAdmin, self).get_form(request, obj, **kwargs)
        form.base_fields['description'].widget.attrs['style'] = 'width: 60em;height: 15em;'
        return form

    def seen_count(self, obj):
        return obj.seen_cnt

    def id(self, obj):
        return obj.id

    def files_link(self, obj):

        s = ""
        for file in obj.files.all():
            s += '<a href="{}"> {} </a><br>'.format(
                file.link,
                file.orig_name
            )
        if s == "":
            return "بدون پرونده"
        return format_html(s)

    def post_class(self, obj):
        return format_html(
            '<a href="/admin/klass/class/{id}/change/"> {caption} </a>'.format(
                id=str(obj.klass.id),
                caption=obj.klass.caption
            )
        )

    def post_writer(self, obj):
        return format_html(
            '<a href="/admin/user/user/{}/change/"> {} {} {}</a>'.format(
                str(obj.writer.id),
                obj.writer.username,
                obj.writer.first_name,
                obj.writer.last_name,

            )
        )

    seen_count.admin_order_field = '-seen_cnt'


class PostUserActivityAdmin(admin.ModelAdmin):
    list_display = ('post', 'user', 'seen_date', 'emojis')


class PostSummeryAdmin(admin.ModelAdmin):
    change_list_template = '../templates/post/post_summary_change_list.html'
    date_hierarchy = 'create_date'
    period = 'month'

    list_filter = (PostChartFilter,)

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


admin_site.register(Post, PostAdmin)
admin_site.register(PostUserActivity, PostUserActivityAdmin)
admin_site.register(PostStatistics, PostSummeryAdmin)