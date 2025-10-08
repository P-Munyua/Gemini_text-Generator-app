


# users/forms.py - Add these new forms
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    phone_number = forms.CharField(max_length=20, required=False)
    wechat_id = forms.CharField(max_length=100, required=False)
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone_number', 'wechat_id', 'password1', 'password2')

class SMSLoginForm(forms.Form):
    phone_number = forms.CharField(
        max_length=20,
        label='手机号码',
        widget=forms.TextInput(attrs={'placeholder': '请输入手机号码'})
    )

class PhoneVerificationForm(forms.Form):
    verification_code = forms.CharField(
        max_length=6,
        min_length=6,
        label='验证码',
        widget=forms.TextInput(attrs={'placeholder': '请输入6位验证码'})
    )