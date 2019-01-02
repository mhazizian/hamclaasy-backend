from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html

from apps.my_admin.admin import admin_site
from .models import Class, ClassStudentMembership, ClassStudentMembershipRequest, ClassCoTeacherMembership


# Register your models here.

class ClassAdmin(admin.ModelAdmin):
    date_hierarchy = 'create_date'
    search_fields = [
        'owner__username', 'owner__last_name', 'owner__first_name',
        'title', 'school_name'
    ]
    list_display = (
        'title', 'school_name', 'gender', 'grade', 'owner',
        'std_count', 'story_count', 'Announcement_count', 'create_date',
        'post_count'
    )
    list_filter = ('create_date', 'grade', 'gender', 'is_test_class')
    raw_id_fields = ('owner', 'image', 'banner')

    fieldsets = (
        (None, {
            'fields': (
                'school_name', 'title', 'grade',
                'gender', 'create_date', 'std_count', 'post_count'
            )
        }),
        ('Students', {
            'classes': ('collapse',),
            'fields': ('class_students',),
            'description': '<h3>دانش آموزان کلاس:</h3>',
        }),
        ('Posts', {
            'classes': ('collapse',),
            'fields': ('story', 'Announcement'),
            'description': '<h3>مطالب موجود در کلاس</h3>',
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (
                'description', 'image', 'owner', 'id', 'is_test_class', 'new_message_count', 'banner'
            ),
        }),
    )

    readonly_fields = (
        'std_count', 'post_count', 'class_students',
        'id', 'Announcement', 'story'
    )

    def get_queryset(self, request):
        qs = super(ClassAdmin, self).get_queryset(request)
        return qs.annotate(post_count=Count('published_post', distinct=True)) \
            .annotate(std_count=Count('students', distinct=True))

    def post_count(self, obj):
        return obj.post_count

    def id(self, obj):
        return str(obj.id)

    def std_count(self, obj):
        return obj.std_count

    def story_count(self, obj):
        return obj.posts.filter(type='S').count()

    def Announcement_count(self, obj):
        return obj.posts.filter(type='A').count()

    def class_students(self, obj):
        s = ""
        for child in obj.students.all():
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/user/user/{id}/change/"> {first_name} {last_name} &#09; </a>' \
                 '</li>'.format(
                id=str(child.id),
                first_name=child.first_name,
                last_name=child.last_name,
            )
        if s == "":
            return "بدون دانش آموز"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def story(self, obj):
        s = ""
        for post in obj.posts.filter(type='S').order_by('-create_date'):
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/post/post/{}/change/"> {} </a>' \
                 ': محتوا {}' \
                 '</li>'.format(
                str(post.id),
                post.title if (post.title and post.title != '') else 'مطلب',
                post.description

            )
        if s == "":
            return "بدون مطلب"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def Announcement(self, obj):
        s = ""
        for post in obj.posts.filter(type='A').order_by('-create_date'):
            s += '<li style="list-style-type: square;">' \
                 '<a href="/admin/post/post/{}/change/"> {} </a>' \
                 ': محتوا {}' \
                 '</li>'.format(
                str(post.id),
                post.title if (post.title and post.title != '') else 'مطلب',
                post.description

            )
        if s == "":
            return "بدون مطلب"
        return format_html(
            '<ul>' + s + '</ul>'
        )

    def has_change_permission(self, request, obj=None):
        return (
                request.user.is_superuser
                or (
                        request.method in ['GET', 'HEAD']
                        and super().has_change_permission(request, obj)
                )
        )

    post_count.admin_order_field = '-post_count'
    std_count.admin_order_field = '-std_count'


class ClassStudentMembershipAdmin(admin.ModelAdmin):
    list_display = ('klass', 'student', 'joined_date', 'join_method', 'first_name', 'last_name')
    search_fields = ['invite_code', 'student__first_name', 'student__last_name', ]


class ClassStudentMembershipRequestAdmin(admin.ModelAdmin):
    list_display = ('klass', 'student', 'request_date', 'join_method')


class ClassCoTeacherMembershipRequestAdmin(admin.ModelAdmin):
    list_display = (
        'co_teacher', 'klass', 'add_student_permission', 'edit_student_permission', 'remove_student_permission',
        'add_story_permission', 'edit_story_permission', 'remove_story_permission',
        'add_announcement_permission', 'edit_announcement_permission', 'remove_announcement_permission',
        'add_badge_permission', 'edit_badge_permission', 'remove_badge_permission',
        'assign_badge_permission', 'conversation_access_permission'
    )


admin_site.register(Class, ClassAdmin)
admin_site.register(ClassCoTeacherMembership, ClassCoTeacherMembershipRequestAdmin)
admin_site.register(ClassStudentMembership, ClassStudentMembershipAdmin)
admin_site.register(ClassStudentMembershipRequest, ClassStudentMembershipRequestAdmin)
