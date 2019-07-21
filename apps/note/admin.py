from apps.my_admin.admin import admin_site
from django.contrib import admin

from apps.note.models import Note


class NoteAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    list_display = ('description', 'create_date', 'creator', 'klass', 'student', 'feed_back')
    list_filter = ('create_date', 'feed_back',)
    search_fields = ('description', 'klass__school_name', 'user__username',)


admin_site.register(Note, NoteAdmin)