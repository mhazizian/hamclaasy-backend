from apps.my_admin.admin import admin_site
from utils.common import fix_extra_enter_ckeditor, clean_html_tags
from .models import Content
from django.contrib import admin
from ckeditor.widgets import CKEditorWidget


# Register your models here.

class ContentAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = []
    list_display = ('type', 'title', 'create_date', 'visited_count')
    list_filter = ('type', 'has_notification',)

    fieldsets = (
        (None, {
            'fields': (
                'type', 'audience', 'title', 'description',
                'link', 'cover_file', 'files',
                'visited_count', 'create_date',
            )
        }),
        ('Notification', {
            'classes': ('collapse',),
            'fields': (
                'has_notification', 'notification_title',
                'notification_body',
            ),
            'description': '<h3>پنل ارسال اعلانات:</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'seen_users', 'id'
            ),
        }),
    )

    readonly_fields = ('id', 'create_date', 'visited_count', 'seen_users')

    def get_form(self, request, obj=None, **kwargs):
        form = super(ContentAdmin, self).get_form(request, obj, **kwargs)

        if (not obj) or obj.type == 'WV':
            form.base_fields['description'].widget = CKEditorWidget()

        return form

    def id(self, obj):
        return obj.id

    def save_model(self, request, obj, form, change):
        if form.instance.type in ['SS', 'NS', 'SA', 'NA'] and not obj.id:
            new_desc = fix_extra_enter_ckeditor(form.instance.description)
            new_desc = clean_html_tags(new_desc)
            form.instance.description = new_desc

        if form.instance.type == 'VW':
            new_desc = fix_extra_enter_ckeditor(form.instance.description)
            form.instance.description = new_desc

        super().save_model(request, obj, form, change)


admin_site.register(Content, ContentAdmin)
