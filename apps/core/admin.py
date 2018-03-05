from django.contrib import admin

from apps.my_admin.admin import admin_site
from .models import FAQ


class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'answer', 'order', )
    readonly_fields = ('create_date', )


admin_site.register(FAQ, FAQAdmin)
