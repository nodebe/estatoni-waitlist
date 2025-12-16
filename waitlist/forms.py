from django import forms
from .models import WaitlistEntry


class WaitlistForm(forms.ModelForm):
    """Form for waitlist email collection"""

    class Meta:
        model = WaitlistEntry
        fields = ['first_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Enter your first name',
                'id': 'firstName',
                'class': 'form-input'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'you@example.com',
                'id': 'email',
                'class': 'form-input'
            }),
        }
        labels = {
            'first_name': 'First Name',
            'email': 'Email Address',
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if WaitlistEntry.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already on the waitlist.")
        return email
