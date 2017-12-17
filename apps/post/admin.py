from .models import Post, PostUserActivity
from django.contrib import admin


# Register your models here.

class PostAdmin(admin.ModelAdmin):
    list_display = ('type', 'title', 'writer', 'klass', 'create_date', 'seen_count')

    readonly_fields = ('seen_count',)

    def seen_count(self, obj):
        return obj.seen_count


class PostUserActivityAdmin(admin.ModelAdmin):
    list_display = ('post', 'user', 'seen_date', 'emojis')


admin.site.register(Post, PostAdmin)
admin.site.register(PostUserActivity, PostUserActivityAdmin)
