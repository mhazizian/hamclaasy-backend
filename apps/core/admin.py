from ckeditor.widgets import CKEditorWidget
from django.contrib import admin

from apps.my_admin.admin import admin_site
from utils.common import fix_extra_enter_ckeditor
from .models import FAQ


class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'answer', 'order',)
    readonly_fields = ('create_date',)

    def get_form(self, request, obj=None, **kwargs):
        form = super(FAQAdmin, self).get_form(request, obj, **kwargs)
        form.base_fields['answer'].widget = CKEditorWidget()
        return form

    def save_model(self, request, obj, form, change):
        new_desc = fix_extra_enter_ckeditor(form.instance.description)
        form.instance.description = new_desc

        super().save_model(request, obj, form, change)


admin_site.register(FAQ, FAQAdmin)
