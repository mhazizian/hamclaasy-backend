from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login

from django.core.urlresolvers import reverse_lazy
from django.shortcuts import redirect, render_to_response
from django.template.context_processors import csrf
from django.views.generic import TemplateView, View

from oauth2_provider.models import Application

from collections import namedtuple

ApiUrl = namedtuple('ApiUrl', 'name, url')


def create_context_username_csrf(request):
    context = {}
    context.update(csrf(request))
    context['form'] = AuthenticationForm
    return context


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect(reverse_lazy('core:profile'))

        context = create_context_username_csrf(request)
        return render_to_response('login.html', context=context)

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            client_id = request.GET.get('client_id')
            try:
                application = Application.objects.get(client_id=client_id)
                redirect_uris = application.redirect_uris
                if redirect_uris:
                    return redirect(redirect_uris)
            except Application.DoesNotExist:
                pass
            return redirect(reverse_lazy('core:login'))

        context = create_context_username_csrf(request)
        context['form'] = form

        return render_to_response('login.html', context=context)


class ProfileView(TemplateView):
    login_required = True
    template_name = 'profile.html'
