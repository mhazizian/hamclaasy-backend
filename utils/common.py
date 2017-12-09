import random
from django.utils.crypto import get_random_string


def get_random_5_digit():
    random_number = random.randint(10000, 99999)
    return random_number


def get_random_32_digit_string():
    random_string = get_random_string(
        length=32, allowed_chars='abcdefghijklmnopqrstuvwxyz0123456789')
    return random_string
