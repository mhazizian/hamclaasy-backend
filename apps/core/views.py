import json
from datetime import datetime, timedelta

from django.contrib.auth.models import update_last_login
from django.contrib.auth.views import deprecate_current_app
from django.http import JsonResponse, HttpResponse

from django.http import JsonResponse, HttpResponse, HttpResponseRedirect

from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils.translation import ugettext_lazy as _
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout, REDIRECT_FIELD_NAME
from django.core.urlresolvers import reverse_lazy
from django.shortcuts import redirect, render_to_response, render
from django.template.context_processors import csrf
from django.views.generic import TemplateView, View
from django.utils.decorators import method_decorator
from django.views.decorators.debug import sensitive_post_parameters
from oauth2_provider.contrib.rest_framework import OAuth2Authentication

from oauth2_provider.models import Application, AccessToken
from oauth2_provider.settings import oauth2_settings
from oauth2_provider.views.mixins import OAuthLibMixin
from oauthlib.oauth2.rfc6749.tokens import random_token_generator
from urllib import parse

from rest_framework import status, permissions, generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.models import FAQ
from apps.core.serializers import FAQSerializer, LogoutSerializer
from apps.file.models import File
from apps.notification.models import delete_device_by_id
from apps.user.permissions import has_class_permission, ConversationPermission
from hamclassy.settings import LOGOUT_REDIRECT_URL
from utils.aes_cipher import decrypt, encrypt


def authentication_context_csrf(request):
    context = {}
    context.update(csrf(request))
    context['form'] = AuthenticationForm
    return context


def redirect_to_consumer_page(request):
    client_id = request.GET.get('client_id')

    if client_id is None:
        return redirect(reverse_lazy('core:profile'))

    try:
        application = Application.objects.get(client_id=client_id)
    except Application.DoesNotExist:
        messages.warning(request, _('Application does not exist'))
        return redirect(reverse_lazy('core:profile'))

    redirect_uris = application.redirect_uris
    if not redirect_uris:
        messages.warning(request, _('Redirect URI does not exist'))
        return redirect(reverse_lazy('core:profile'))

    expires = datetime.now() + timedelta(
        seconds=settings.IMPLICIT_ACCESS_TOKEN_EXPIRE_SECONDS)
    access_token = AccessToken.objects.create(
        user=request.user,
        application=application,
        token=random_token_generator(request),
        expires=expires,
        scope=settings.OAUTH2_PROVIDER['SCOPES']
    )
    url = "{}?access_token={}&backtory_token={}&is_teacher={}&is_parent={}".format(
        redirect_uris,
        access_token.token,
        encrypt(access_token.token),
        'true' if request.user.is_teacher else 'false',
        'true' if request.user.is_parent else 'false'
    )
    return redirect(url)


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect_to_consumer_page(request)

        context = authentication_context_csrf(request)
        return render_to_response('login.html', context=context)

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect_to_consumer_page(request)

        context = authentication_context_csrf(request)
        context['form'] = form
        return render_to_response('login.html', context=context)


class LogoutView(APIView):
    """
    API endpoint for logout user alongside with unregistering it's registered device
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = LogoutSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        device_id = serializer.validated_data['device_id']
        if device_id:
            delete_device_by_id(request.user, device_id)

        user, token = OAuth2Authentication().authenticate(request)
        AccessToken.objects.filter(token=token).delete()

        # return self.get(request, *args, **kwargs)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def get(self, request, *args, **kwargs):
        device_id = self.request.query_params.get('device_id', None)
        if device_id:
            delete_device_by_id(request.user, device_id)

        user, token = OAuth2Authentication().authenticate(request)
        AccessToken.objects.filter(token=token).delete()

        logout(request)
        return HttpResponseRedirect(LOGOUT_REDIRECT_URL)


@api_view(['GET', 'POST'])
@csrf_exempt
@deprecate_current_app
def logout(request, next_page=None,
           template_name='registration/logged_out.html',
           redirect_field_name=REDIRECT_FIELD_NAME,
           extra_context=None):
    r = OAuth2Authentication().authenticate(request)
    if r and request.user:
        user, token = r
        AccessToken.objects.filter(token=token).delete()

    if request.method == 'POST' and request.user:
        device_id = request.POST.get('device_id', None)
        if device_id:
            delete_device_by_id(request.user, device_id)

        return HttpResponse(status=204, content_type='application/json')

    return LogoutView.as_view(
        next_page=next_page,
        template_name=template_name,
        redirect_field_name=redirect_field_name,
        extra_context=extra_context,
    )(request)


@method_decorator(csrf_exempt, name="dispatch")
class TokenView(OAuthLibMixin, View):
    """
    Implements an endpoint to provide access tokens

    The endpoint is used in the following flows:
    * Authorization code
    * Password
    * Client credentials
    """
    server_class = oauth2_settings.OAUTH2_SERVER_CLASS
    validator_class = oauth2_settings.OAUTH2_VALIDATOR_CLASS
    oauthlib_backend_class = oauth2_settings.OAUTH2_BACKEND_CLASS

    @method_decorator(sensitive_post_parameters("password"))
    def post(self, request, *args, **kwargs):
        url, headers, body, status = self.create_token_response(request)
        json_body = json.loads(body)
        if 'error' not in json_body:
            json_body['backtory_token'] = encrypt(json_body['access_token'])
        response = HttpResponse(content=json.dumps(json_body), status=status)

        for k, v in headers.items():
            response[k] = v
        return response


class FAQList(generics.ListAPIView):
    """
    List all of FAQs.
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = FAQSerializer

    def get_queryset(self):
        return FAQ.objects.order_by('order')


class ProfileView(TemplateView):
    login_required = True
    template_name = 'profile.html'


class InitialView(APIView):
    # permission_classes = (permissions.AllowAny,)

    def post(self, request, format=None):
        user = request.user
        update_last_login(None, user)

        response = {
            'id': user.id,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'gender': user.gender,
            'image_link': user.image_link,
            'is_teacher': user.is_teacher,
            'is_parent': user.is_parent,
            'user_guide_seen_state': user.user_guide_seen_state,

            'android_force_update': settings.ANDROID_FORCE_UPDATE,
            'android_min_valid_version': settings.ANDROID_MIN_VALID_VERSION,
            'android_latest_version': settings.ANDROID_LATEST_VERSION,

            'android_min_valid_ver': settings.ANDROID_MIN_VALID_VER,
            'android_latest_ver': settings.ANDROID_LATEST_VER,
            'android_download_link': settings.ANDROID_DOWNLOAD_LINK,

            'story_max_text_length': settings.STORY_MAX_TEXT_LENGTH,
            'announcement_max_text_length': settings.ANNOUNCEMENT_MAX_TEXT_LENGTH,
            'message_max_text_length': settings.MESSAGE_MAX_TEXT_LENGTH,
        }
        return Response(data=response, status=status.HTTP_200_OK)


@csrf_exempt
def backtory_download_webhook(request):
    # TODO: Remove this line
    return JsonResponse(dict(accept=True))

    data = json.loads(request.body.decode("utf-8"))
    domain = data['domain']
    resource = data['resource']
    parameters = data['parameters']
    # user_agent = data['headers'].get('user-agent')

    file_uuid = data['headers'].get('Y-Storage-File-UUID')
    uuid_parameter = parameters.get('uuid')
    if not file_uuid and uuid_parameter:
        file_uuid = parse.unquote(uuid_parameter[0])

    encrypted_token = data['headers'].get('Y-Storage-Token')
    token_parameter = parameters.get('token')
    if not encrypted_token and token_parameter:
        encrypted_token = parse.unquote(token_parameter[0])

    if resource.startswith('/hamclassy/public/'):
        return JsonResponse(dict(accept=True))
    if domain == 'cdn.backtory.com':
        return JsonResponse(dict(accept=True))

    try:
        file_obj = File.objects.get(uuid=file_uuid)
    except File.DoesNotExist:
        return JsonResponse(dict(accept=False))

    if file_obj.is_public:
        return JsonResponse(dict(accept=True))

    if not encrypted_token:
        return JsonResponse(dict(accept=False))

    token = decrypt(encrypted_token)
    try:
        access_token = AccessToken.objects.get(token=token)
    except AccessToken.DoesNotExist:
        return JsonResponse(dict(accept=False))

    if access_token.is_expired():
        return JsonResponse(dict(accept=False))

    user = access_token.user
    klass = file_obj.klass
    conversation = file_obj.conversation

    if klass and (not has_class_permission(user, klass)):
        return JsonResponse(dict(accept=False))

    if conversation and (not ConversationPermission.has_perm(user, conversation)):
        return JsonResponse(dict(accept=False))

    return JsonResponse(dict(accept=True))


def faq_view(request):
    serialized_faqs = FAQSerializer(instance=FAQ.objects.order_by('order'), many=True).data

    print(serialized_faqs)

    return render(request, 'faq.html', context={"faq_data": serialized_faqs})
