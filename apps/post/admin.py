from django.db import models
from django.db.models import Count
from django.forms import TextInput, Textarea
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from .models import Post, PostUserActivity
from django.contrib import admin


# Register your models here.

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


admin_site.register(Post, PostAdmin)
admin_site.register(PostUserActivity, PostUserActivityAdmin)
