from django.core.management.base import BaseCommand
from openpyxl import Workbook
from apps.user.models import User


class Command(BaseCommand):
    help = "export teachers mobile number to excel file."

    def handle(self, *args, **options):
        queryset = User.objects.filter(is_teacher=True)
        wb = Workbook()
        ws = wb.active
        for user in queryset:
            ws.append([user.first_name, user.last_name, user.gender, user.mobile])

        wb.save("teacher_mobile_number.xlsx")
