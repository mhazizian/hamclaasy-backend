from django.contrib import admin
from fcm_django.models import FCMDevice

from apps.my_admin.admin import admin_site
from hamclassy.settings import ANDROID_LATEST_VER
from .models import MulticastNotification
from fcm_django.admin import DeviceAdmin as FCMDeviceAdmin
from django.contrib.admin import SimpleListFilter


class AppVersionFilter(SimpleListFilter):
    title = 'بر اساس نسخه برنامه'
    parameter_name = 'app_version'

    def lookups(self, request, model_admin):
        return [('last', 'آخرین نسخه')]

    def queryset(self, request, queryset):
        if self.value() == 'last':
            return queryset.filter(
                type="android",
                name__regex=r'^' + ANDROID_LATEST_VER + r'',
            )


class AndroidVersionFilter(SimpleListFilter):
    title = 'بر اساس نسخه اندروید'
    parameter_name = 'android_version'

    def lookups(self, request, model_admin):
        return [(str(x), str(x)) for x in range(15, 28)]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(
                type="android",
                name__regex=r'^\d+\.\d+\.\d+,' + self.value() + r'',
            )


class MulticastNotificationAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = ['title', 'body', 'creator__username']
    list_display = ('title', 'creator', 'create_date')


class MyFCMDeviceAdmin(FCMDeviceAdmin):
    date_hierarchy = 'date_created'
    list_filter = FCMDeviceAdmin.list_filter + ('type', 'date_created', AppVersionFilter, AndroidVersionFilter)
    fields = (
        'name', 'active', 'user', 'device_id', 'registration_id',
        'type', 'app_version', 'android_version', 'device_name',
    )

    readonly_fields = ('app_version', 'android_version', 'device_name')

    def app_version(self, obj):
        if len(obj.name.split(',')) > 1:
            return obj.name.split(',')[0]
        return "--"

    def android_version(self, obj):
        if len(obj.name.split(',')) > 1:
            return obj.name.split(',')[1]
        return "--"

    def device_name(self, obj):
        if len(obj.name.split(',')) > 2:
            return obj.name.split(',')[2]
        return obj.name


admin_site.register(MulticastNotification, MulticastNotificationAdmin)

# fcm_django app
admin_site.register(FCMDevice, MyFCMDeviceAdmin)
