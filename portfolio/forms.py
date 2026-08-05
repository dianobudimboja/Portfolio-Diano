from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Honeypot field: real users never fill this in; bots usually do.
    website = forms.CharField(required=False, widget=forms.HiddenInput())

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Your name', 'autocomplete': 'name', 'required': True
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'you@example.com', 'autocomplete': 'email', 'required': True
            }),
            'subject': forms.TextInput(attrs={
                'placeholder': 'Subject (optional)'
            }),
            'message': forms.Textarea(attrs={
                'placeholder': 'Tell me about the opportunity or project…',
                'rows': 5, 'required': True
            }),
        }

    def clean_website(self):
        value = self.cleaned_data.get('website')
        if value:
            raise forms.ValidationError('Spam detected.')
        return value
