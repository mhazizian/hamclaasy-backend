import json
from datetime import datetime, timedelta

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils.translation import ugettext_lazy as _
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.core.urlresolvers import reverse_lazy
from django.shortcuts import redirect, render_to_response
from django.template.context_processors import csrf
from django.views.generic import TemplateView, View

from oauth2_provider.models import Application, AccessToken
from oauthlib.oauth2.rfc6749.tokens import random_token_generator

from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.file.models import File
from apps.user.permissions import has_class_permission
from utils.aes_cipher import decrypt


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
    url = "{}?access_token={}&is_teacher={}&is_parent={}".format(
        redirect_uris,
        access_token.token,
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


class ProfileView(TemplateView):
    login_required = True
    template_name = 'profile.html'


class InitialView(APIView):
    # permission_classes = (permissions.AllowAny,)

    def post(self, request, format=None):
        response = {
            'is_teacher': request.user.is_teacher,
            'is_parent': request.user.is_parent,
            'force_update': False,
            'latest_android_version': 1
        }
        return Response(data=response, status=status.HTTP_200_OK)


def hamclassy_encrypt(token):
    encoded_token = ''
    for char in token:
        encoded_token += chr(ord(char) + 1)
    return encoded_token


def hamclassy_decrypt(encoded_token):
    token = ''
    for char in encoded_token:
        token += chr(ord(char) - 1)
    return token


@csrf_exempt
def backtory_download_webhook(request):
    data = json.loads(request.body.decode("utf-8"))
    domain = data['domain']
    resource = data['resource']
    file_uuid = data['headers'].get('Y-Storage-File-UUID')
    authorization = data['headers'].get('Y-Storage-Authorization')
    # user_agent = data['headers'].get('user-agent')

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

    if not (authorization and authorization.startswith('Bearer ')):
        return JsonResponse(dict(accept=False))

    access_token_encrypted = authorization[7:]
    access_token = decrypt(access_token_encrypted)
    try:
        access_token_obj = AccessToken.objects.get(token=access_token)
    except AccessToken.DoesNotExist:
        return JsonResponse(dict(accept=False))

    if access_token_obj.is_expired():
        return JsonResponse(dict(accept=False))

    user = access_token_obj.user
    klass = file_obj.klass
    if not has_class_permission(user, klass):
        return JsonResponse(dict(accept=False))

    return JsonResponse(dict(accept=True))
