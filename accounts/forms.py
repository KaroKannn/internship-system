from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import CustomUser, InternshipRequest


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'student_id', 'faculty')


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ('company_name', 'position')
