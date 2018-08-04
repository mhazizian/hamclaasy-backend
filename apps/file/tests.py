from django.test import TestCase, Client
from django.urls import reverse

from apps.core.management.commands.update_data import Command as InitDataBase

client = Client()
client_mobile_number = '989171021717'


def update_database_data(self):
    InitDataBase().handle()

class PublicIconsViewTest(TestCase):
    """

    """

    def test_checks_public_icons(self):
        """
        Checks wheather it returnes list of dictionaries of uuid and link
        """
        categories = ['student_male', 'student_female', 'teacher_or_parents_male', 'teacher_or_parents_female',
                      'class_images_male', 'class_images_female', 'badge_images']

        for category in categories:
            response = client.get('/api/files/public/icons/', {'cat': category})
            for dict_of_icons in response.json():
                self.assertEqual('link' in dict_of_icons, True)
                self.assertEqual('uuid' in dict_of_icons, True)
