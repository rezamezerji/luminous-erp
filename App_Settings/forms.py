# App_Settings / forms.py
from django import forms
from django.contrib.auth.models import Group


class GroupSelectionForm(forms.Form):
    group = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        label="گروه",
        empty_label="--- انتخاب گروه ---",
        required=True,
        error_messages={
            "required": "لطفاً یک گروه انتخاب کنید.",
            "invalid_choice": "گروه انتخاب‌شده معتبر نیست.",
        },
    )
