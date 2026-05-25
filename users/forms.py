from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from users.models import Profile


class RegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=False)
    last_name  = forms.CharField(max_length=50, required=False)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']


class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model   = Profile
        fields  = ['bio', 'avatar', 'website', 'location']
        widgets = {
            'bio':      forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell people about yourself...'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country'}),
            'website':  forms.URLInput(attrs={'placeholder': 'https://yourwebsite.com'}),
        }
