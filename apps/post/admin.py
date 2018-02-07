from django.db import models
from django.forms import TextInput, Textarea

from .models import Post, PostUserActivity
from django.contrib import admin


# Register your models here.

class PostAdmin(admin.ModelAdmin):
    list_display = ('type', 'title', 'writer', 'klass', 'create_date', 'seen_count')

    readonly_fields = ('seen_count',)

    formfield_overrides = {
        models.CharField: {'widget': Textarea(attrs={'rows': 1, 'cols': 30})},
    }

    def get_form(self, request, obj=None, **kwargs):
        form = super(PostAdmin, self).get_form(request, obj, **kwargs)
        form.base_fields['description'].widget.attrs['style'] = 'width: 60em;height: 15em;'
        return form

    def seen_count(self, obj):
        return obj.seen_count


class PostUserActivityAdmin(admin.ModelAdmin):
    list_display = ('post', 'user', 'seen_date', 'emojis')


admin.site.register(Post, PostAdmin)
admin.site.register(PostUserActivity, PostUserActivityAdmin)
