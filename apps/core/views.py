from datetime import datetime, timedelta
from oauth2_provider.models import Application, AccessToken
from oauthlib.oauth2.rfc6749.tokens import random_token_generator
from collections import namedtuple

from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.core.urlresolvers import reverse_lazy
from django.shortcuts import redirect, render_to_response
from django.template.context_processors import csrf
from django.views.generic import TemplateView, View
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from utils import exc
from utils.common import save_file_to_media
from utils.backtory import upload_files, FileItem


def authentication_context_csrf(request):
    context = {}
    context.update(csrf(request))
    context['form'] = AuthenticationForm
    return context


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect(reverse_lazy('core:profile'))

        context = authentication_context_csrf(request)
        return render_to_response('login.html', context=context)

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            client_id = request.GET.get('client_id')

            try:
                application = Application.objects.get(client_id=client_id)
            except Application.DoesNotExist:
                return redirect(reverse_lazy('core:login'))

            redirect_uris = application.redirect_uris
            if not redirect_uris:
                return redirect(reverse_lazy('core:login'))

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

        context = authentication_context_csrf(request)
        context['form'] = form

        return render_to_response('login.html', context=context)


class ProfileView(TemplateView):
    login_required = True
    template_name = 'profile.html'


class FileView(APIView):
    def post(self, request, format=None):
        if not request.FILES:
            raise exc.NullFilesRequestException

        files = []
        for request_file in request.FILES:
            filename = save_file_to_media(request.FILES[request_file])
            files.append(FileItem(filename, '/'))

        response = {
            'saved_files_urls': upload_files(files)
        }
        return Response(data=response, status=status.HTTP_200_OK)


class InitialView(APIView):
    def post(self, request, format=None):
        response = {
            'is_teacher': request.user.is_teacher,
            'is_parent': request.user.is_parent,
            'force_update': False,
            'latest_android_version': 1
        }
        return Response(data=response, status=status.HTTP_200_OK)
