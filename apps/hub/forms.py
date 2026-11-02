from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField(max_length=254)
    message = forms.CharField(max_length=5000, widget=forms.Textarea(attrs={"rows": 6}))
    # Honeypot: hidden from people, so anything typed here came from a bot.
    website = forms.CharField(required=False)

    def clean_name(self):
        # Goes into the email subject, so keep it on one line.
        return " ".join(self.cleaned_data["name"].split())
