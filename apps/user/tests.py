from django.test import TestCase, Client, override_settings
from django.urls import reverse

from apps.core.management.commands.update_data import Command as InitDataBase


# client = Client()
# client_mobile_number = '989171021717'
#
#
# def get_activaion_code():
#     """
#     Generates an activation code
#     """
#     response = client.post(reverse('user:activation_code', args=[client_mobile_number]))
#     return response.json()['code']
#
#
# def get_user_with_registered_mobile_number():
#     """
#     Get user with registered mobile number using activation code
#     """
#     valid_activation_number = get_activaion_code()
#
#     data = {
#         'activation_code': valid_activation_number,
#         'mobile': client_mobile_number
#     }
#     response = client.post(reverse('user:validate_activation_code'), data=data)
#     return client

# def update_database_data(self):
#         InitDataBase().handle()

@override_settings(DEBUG=True)
class AlreadyRegisteredViewTest(TestCase):
    """

    """

    client = Client()
    client_mobile_number = '989171021717'

    def get_activaion_code(self):
        """
        Generates an activation code
        """
        response = self.client.post(reverse('user:activation_code', args=[self.client_mobile_number]))
        return response.json()['code']

    def get_user_with_registered_mobile_number(self):
        """
        Get user with registered mobile number using activation code
        """
        valid_activation_number = self.get_activaion_code()

        data = {
            'activation_code': valid_activation_number,
            'mobile': self.client_mobile_number
        }
        response = self.client.post(reverse('user:validate_activation_code'), data=data)

        return self.client

    def test_checks_unregistered_user_if_already_registered(self):
        """
        Checks if backend correctly states that an unregistered user is not registered.
        """
        response = self.client.get(reverse('user:already_registered', args=[self.client_mobile_number]))

        if self.assertEqual(response.status_code, 200):
            self.assertEqual(response.json()['already_registered'], False)

    def test_checks_registered_user_if_already_registered(self):
        """
        Checks if backend correctly states that registered user is registered.
        """
        client = self.get_user_with_registered_mobile_number()

        response = client.get(reverse('user:already_registered', args=[self.client_mobile_number]))

        if self.assertEqual(response.status_code, 200):
            self.assertEqual(response.json()['already_registered'], True)


@override_settings(DEBUG=True)
class MobileActivationCodeViewTest(TestCase):
    """
    Testing that Mobile Activation Code works properly.
    """
    client = Client()
    client_mobile_number = '989171021717'

    def test_get_valid_activation_code_for_unregistered_user(self):
        """
        Checks if backend returnes a regiateration code
        """
        response = self.client.post(reverse('user:activation_code', args=[self.client_mobile_number]))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, 'code')

        activation_number = response.json()['code']

        self.assertEqual(activation_number != None, True)


@override_settings(DEBUG=True)
class ValidateMobileActivationCodeViewTest(TestCase):
    """

    """
    client = Client()
    client_mobile_number = '989171021717'

    def get_activaion_code(self):
        """
        Generates an activation code
        """
        response = self.client.post(reverse('user:activation_code', args=[self.client_mobile_number]))
        return response.json()['code']

    def test_register_with_invalid_activation_number(self):
        """
        Checking if backend responses negatively to invalid activation number.
        """
        invalid_activation_number = self.get_activaion_code() + 1

        data = {
            'activation_code': invalid_activation_number,
            'mobile': self.client_mobile_number
        }

        response = self.client.post(reverse('user:validate_activation_code'), data=data)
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
            'mobile': self.client_mobile_number
        }
        response = self.client.post(reverse('user:validate_activation_code'), data=data)

        if self.assertEqual(response.status_code, 200):
            self.assertContains(response, 'is_valid')
            self.assertEqual(response.json()['is_valid'], True)


@override_settings(DEBUG=True)
class SignUpViewTest(TestCase):
    """

    """
    client = Client()
    client_mobile_number = '989171021717'

    def update_database_data(self):
        InitDataBase().handle()

    def get_public_icon(self, category):
        """
        Requests using an input argument to get a proper pubic incon
        :return: json consisting link and uuid
        """
        self.response = self.client.get('/api/files/public/icons/', {'cat': category})

        return self.response.json()[0]['uuid']

    def get_activaion_code(self):
        """
        Generates an activation code
        """
        with self.settings(DEBUG=True):
            response = self.client.post(reverse('user:activation_code', args=[self.client_mobile_number]))
        return response.json()['code']

    def test_signup_new_user(self):
        """
        signs up using credentials and choosen icon
        """
        self.update_database_data()

        image_uuid = self.get_public_icon(category='student_male')
        code = self.get_activaion_code()

        data = {
            "mobile": self.client_mobile_number,
            "password": "1734516885",
            "first_name": "ali",
            "last_name": "alizade",
            "gender": "M",
            "is_teacher": True,
            "is_parent": True,
            "code": code,
            "image_uuid": image_uuid
        }

        response = self.client.post(reverse('user:signup'), data=data)
        if self.assertEqual(response.status_code, 201):
            self.assertContains(response, 'is_busy')
            self.assertContains(response, 'id')

    # TODO : check why we are not able to call update_data command twice in Test mode.
    # def test_signup_twice(self):
    #     """
    #     :return:
    #     """
    #     # self.update_database_data()
    #
    #     # user's first-time instantiation
    #     image_uuid = self.get_public_icon(category='student_male')
    #     code = self.get_activaion_code()
    #     data = {
    #         "mobile": self.client_mobile_number,
    #         "password": "1734516885",
    #         "first_name": "ali",
    #         "last_name": "alizade",
    #         "gender": "M",
    #         "is_teacher": True,
    #         "is_parent": True,
    #         "code": code,
    #         "image_uuid": image_uuid
    #     }
    #     response = self.client.post(reverse('user:signup'), data=data)
    #
    #     self.assertEqual(response.status_code, 201)
    #
    #     # user's second-time instantiation
    #
    #     image_uuid = self.get_public_icon(category='teacher_or_parents_male')
    #     code = self.get_activaion_code()
    #     data = {
    #         "mobile": self.client_mobile_number,
    #         "password": "1734516885",
    #         "first_name": "ali",
    #         "last_name": "alizade",
    #         "gender": "M",
    #         "is_teacher": True,
    #         "is_parent": True,
    #         "code": code,
    #         "image_uuid": image_uuid
    #     }
    #     response = self.client.post(reverse('user:signup'), data=data)
    #     self.assertEqual(response.status_code, 500)
    #     self.assertEqual(response.json()['type'], 'VerificationCodeIsNotValidException')

    # def test_signup_with_wrong_activation_code(self):
    #     """
    #     :return:
    #     """
    #     # self.update_database_data()
    #
    #     # user's first-time instantiation
    #     image_uuid = self.get_public_icon(category='student_male')
    #     code = self.get_activaion_code()
    #     data = {
    #         "mobile": self.client_mobile_number,
    #         "password": "1734516885",
    #         "first_name": "ali",
    #         "last_name": "alizade",
    #         "gender": "M",
    #         "is_teacher": True,
    #         "is_parent": True,
    #         "code": code + 1,
    #         "image_uuid": image_uuid
    #     }
    #     response = self.client.post(reverse('user:signup'), data=data)
    #
    #     self.assertEqual(response.status_code, 404)
    #     self.assertEqual(response.json()['type'], 'VerificationCodeIsNotValidException')
