from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class CheckoutForm(forms.Form):
    mesa = forms.IntegerField(min_value=1, max_value=999, label='Número de mesa')
    notas = forms.CharField(
        required=False, widget=forms.Textarea(attrs={'rows': 2}), label='Notas del pedido'
    )
