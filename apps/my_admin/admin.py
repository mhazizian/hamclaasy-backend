from django.contrib.admin import AdminSite
from django.conf.urls import url
from django.template.response import TemplateResponse
from django.urls import reverse
from django.views.decorators.cache import never_cache

from . import views


class MyAdminSite(AdminSite):
    site_title = "مدیریت همکلاسی"
    site_header = "مدیریت وبگاه هم‌کلاسی"

    def get_urls(self):
        urls = super(MyAdminSite, self).get_urls()
        my_urls = [
            url(r'^report/user/$', self.admin_view(views.user_report), name="user_report"),
        ]
        return my_urls + urls

    @never_cache
    def index(self, request, extra_context=None):
        """
        Displays the main admin index page, which lists all of the installed
        apps that have been registered in this site.
        """
        app_list = self.get_app_list(request)

        context = dict(
            self.each_context(request),
            title=self.index_title,
            app_list=app_list,
        )
        context.update(extra_context or {})

        context['app_list'].append(
            {
                "name": "آمارهای سایت همکلاسی",
                "app_label": "report",
                "app_url": "#",
                "models": [
                    {
                        "name": "گزارش کاربران",
                        "admin_url": reverse('admin:user_report'),
                        "perms": {'add': False, 'change': False, "delete": False}
                    },

                ]
            }
        )

        request.current_app = self.name
        return TemplateResponse(request, self.index_template or 'admin/index.html', context)


admin_site = MyAdminSite()
