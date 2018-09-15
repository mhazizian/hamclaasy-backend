import hashlib

from django.contrib.auth.models import AnonymousUser

from utils import exc
from .models import User
from .managers import hash_password
from utils.common import represents_int, normalize_mobile


class AuthBackend(object):
    """
    Authenticates users using custom hashing algorithm
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if represents_int(username):
            try:
                username = normalize_mobile(username)
            except exc.MobileInvalidException:
                return AnonymousUser

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return AnonymousUser

        user.has_access(raise_exception=True)

        if user.has_new_password:
            hashed_pass = hash_password(user.create_date, password)
            if user.password == hashed_pass.decode('utf-8') and self.user_can_authenticate(user):
                user.access_approved()
                return user

            user.access_denied()
            return AnonymousUser
        else:
            if user.password == hashlib.md5(password).hexdigest():
                user._update_password(password)
                user.access_approved()
                return user

            user.access_denied()
            return AnonymousUser

    def user_can_authenticate(self, user):
        """
        Reject users with is_active=False. Custom user models that don't have
        that attribute are allowed.
        """
        is_active = getattr(user, 'is_active', None)
        return is_active or is_active is None

    def get_user(self, user_id):
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

        return user if self.user_can_authenticate(user) else None
