from django import forms

class AddToCartForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "style": "width:100px; display:inline-block;"
        })
    )


class CheckoutForm(forms.Form):
    name = forms.CharField(widget=forms.TextInput(attrs={
        "class": "form-control", "placeholder": "Enter your name"
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        "class": "form-control", "placeholder": "Enter your email"
    }))
    phone = forms.CharField(widget=forms.TextInput(attrs={
        "class": "form-control", "placeholder": "Enter your phone"
    }))
    address = forms.CharField(widget=forms.Textarea(attrs={
        "class": "form-control", "placeholder": "Enter delivery address", "rows": 3
    }))
