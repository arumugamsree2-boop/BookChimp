from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Subscriber, Review


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(
        attrs={"class": "form-control", "placeholder": "Email Address"}))

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"class": "form-control", "placeholder": "Username"})
        self.fields["password1"].widget.attrs.update({"class": "form-control", "placeholder": "Password"})
        self.fields["password2"].widget.attrs.update({"class": "form-control", "placeholder": "Confirm Password"})


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.Select(attrs={"class": "form-select"}, choices=Review.RATING_CHOICES),
            "comment": forms.Textarea(attrs={
                "class": "form-control", "rows": 3, "placeholder": "Share your thoughts about this book..."
            }),
        }


class CouponForm(forms.Form):
    code = forms.CharField(max_length=30, widget=forms.TextInput(
        attrs={"class": "form-control", "placeholder": "Enter coupon code"}))


class SubscriberForm(forms.ModelForm):
    class Meta:
        model = Subscriber
        fields = ["email"]
        widgets = {
            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your email address",
            })
        }


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=150, widget=forms.TextInput(
        attrs={"class": "form-control", "placeholder": "Full Name"}))
    email = forms.EmailField(widget=forms.EmailInput(
        attrs={"class": "form-control", "placeholder": "Email Address"}))
    address = forms.CharField(max_length=255, required=False, widget=forms.TextInput(
        attrs={"class": "form-control", "placeholder": "Delivery Address"}))
