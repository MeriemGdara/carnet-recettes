from django.contrib import messages
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import InscriptionForm


class InscriptionView(CreateView):
    form_class = InscriptionForm
    template_name = 'accounts/inscription.html'
    success_url = reverse_lazy('recipes:recipe_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Bienvenue ! Votre compte a été créé.")
        return response