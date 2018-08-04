from django.test import TestCase, Client
from django.urls import reverse

from apps.core.management.commands.update_data import Command as InitDataBase


class MobileActivationCodeViewTest(TestCase):
    """
    Testing that Mobile Activation Code works properly.
    """
    # Ali Jamali is used as global client and going to be used in multiple tests.
    ali_jamali = Client()
    ali_jamali_mobile_number = '989171021717'

    def update_database_data(self):
        InitDataBase().handle()

    def get_activaion_code(self):
        """
        Generates an activation code
        """
        response = self.ali_jamali.post(reverse('user:activation_code', args=[self.ali_jamali_mobile_number]))
        return response.json()['code']

    def get_user_with_registered_mobile_number(self):
        """
        Get user with registered mobile number using activation code
        """
        valid_activation_number = self.get_activaion_code()

        data = {
            'activation_code': valid_activation_number,
            'mobile': self.ali_jamali_mobile_number
        }
        response = self.ali_jamali.post(reverse('user:validate_activation_code'), data=data)

        return self.ali_jamali

    def get_public_icon(self, category):
        """
        Requests using an input argument to get a proper pubic incon
        :return: json consisting link and uuid
        """
        self.response = self.ali_jamali.get('/api/files/public/icons/', {'cat': category})

        return self.response.json()[0]

    def test_checks_unregistered_user_if_already_registered(self):
        """
        Checks if backend correctly states that an unregistered user is not registered.
        """
        response = self.ali_jamali.get(reverse('user:already_registered', args=[self.ali_jamali_mobile_number]))

        if self.assertEqual(response.status_code, 200):
            self.assertEqual(response.json()['already_registered'], False)

    def test_get_valid_activation_code_for_unregistered_user(self):
        """
        Checks if backend returnes a regiateration code
        """
        response = self.ali_jamali.post(reverse('user:activation_code', args=[self.ali_jamali_mobile_number]))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, 'code')

        activation_number = response.json()['code']

        self.assertEqual(activation_number != None, True)

    def test_register_with_invalid_activation_number(self):
        """
        Checking if backend responses negatively to invalid activation number.
        """
        invalid_activation_number = self.get_activaion_code() + 1

        data = {
            'activation_code': invalid_activation_number,
            'mobile': self.ali_jamali_mobile_number
        }

        response = self.ali_jamali.post(reverse('user:validate_activation_code'), data=data)
        # print(response.status_code)
        self.assertEqual(response.status_code, 404)
        # print(response.json())
        if self.assertEqual('type' in response.json(), True):
            self.assertEqual(response.json()['type'], 'VerificationCodeIsNotValidException')

    def test_register_with_valid_activation_number(self):
        """
        Checking if backend responses positively to valid activation number.
        """
        valid_activation_number = self.get_activaion_code()

        data = {
            'activation_code': valid_activation_number,
            'mobile': self.ali_jamali_mobile_number
        }
        response = self.ali_jamali.post(reverse('user:validate_activation_code'), data=data)

        if self.assertEqual(response.status_code, 200):
            self.assertContains(response, 'is_valid')
            self.assertEqual(response.json()['is_valid'], True)

    def test_checks_registered_user_if_already_registered(self):
        """
        Checks if backend correctly states that registered user is registered.
        """
        self.ali_jamali = self.get_user_with_registered_mobile_number()

        response = self.ali_jamali.get(reverse('user:already_registered', args=[self.ali_jamali_mobile_number]))

        if self.assertEqual(response.status_code, 200):
            self.assertEqual(response.json()['already_registered'], True)

    def test_checks_public_icons(self):
        """
        Checks wheather it returnes list of dictionaries of uuid and link
        """
        categories = ['student_male', 'student_female', 'teacher_or_parents_male', 'teacher_or_parents_female',
                      'class_images_male', 'class_images_female', 'badge_images']

        for category in categories:
            response = self.ali_jamali.get('/api/files/public/icons/', {'cat': category})
            for dict_of_icons in response.json():
                self.assertEqual('link' in dict_of_icons, True)
                self.assertEqual('uuid' in dict_of_icons, True)

    def test_signup_new_user(self):
        """
        signs up using credentials and choosen icon
        """
        self.update_database_data()

        image_uuid = self.get_public_icon(category='student_male')
        code = self.get_activaion_code()

        data = {
            "mobile": self.ali_jamali_mobile_number,
            "password": "1734516885",
            "first_name": "Ali",
            "last_name": "Jamali",
            "gender": "M",
            "is_teacher": True,
            "is_parent": True,
            "code": code,
            "image_uuid": "168f6966-99de-445b-91c1-02839d6821e5"
        }

        response = self.ali_jamali.post(reverse('user:signup'), data=data)
        if self.assertEqual(response.status_code, 201):
            self.assertContains(response, 'is_busy')
            self.assertContains(response, 'id')
