from django import forms
from .models import *
from django.contrib.auth.forms import PasswordResetForm,AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _





class ProductSearchForm(forms.Form):
    query = forms.CharField(max_length=100, required=False, label="Search")
    category = forms.ChoiceField(choices=[(x.id, x.name) for x in Category.objects.all()], required=False, label="Category")
    min_price = forms.DecimalField(max_digits=10, decimal_places=2, required=False, label="Min Price")
    max_price = forms.DecimalField(max_digits=10, decimal_places=2, required=False, label="Max Price")
    min_rating = forms.IntegerField(min_value=1, max_value=5, required=False, label="Min Rating")



class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-2 rounded bg-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-blue-500'
            })

            field.required = True

class CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'w-full p-3 bg-gray-700 text-white rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50 placeholder-gray-400',
                'placeholder': field.label
            })



class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2']




class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(label=_("Email Address"), max_length=254)

    def clean_email(self):
        email = self.cleaned_data.get('email')

        return email

class VerificationCodeForm(forms.Form):
    code = forms.CharField(max_length=6)




class CustomLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super(CustomLoginForm, self).__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'w-full p-2 bg-gray-700 text-white rounded',
            'placeholder': 'Username'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'w-full p-2 bg-gray-700 text-white rounded',
            'placeholder': 'Password'
        })



class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email']

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'phone_number', 'profile_picture']




class UpgradeForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['is_premium']



class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'image', 'category', 'zip_file']


    zip_file = forms.FileField(required=False)


    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(parent_category__isnull=True),
        empty_label="Select a Category",
        required=True,
    )


    subcategory = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        empty_label="Select a Subcategory",
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)


        style_class = 'w-full p-3 bg-gray-800 text-white border-2 border-gray-700 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
        for field_name in self.fields:
            self.fields[field_name].widget.attrs.update({'class': style_class})


        if 'category' in self.data:
            try:
                category_id = int(self.data.get('category'))
                self.fields['subcategory'].queryset = Category.objects.filter(parent_category_id=category_id)
            except (ValueError, TypeError):
                self.fields['subcategory'].queryset = Category.objects.none()
        elif self.instance.pk and self.instance.category:
            self.fields['subcategory'].queryset = Category.objects.filter(parent_category=self.instance.category)





class MessageForm(forms.Form):
    recipient = forms.CharField(max_length=150)
    message = forms.CharField(widget=forms.Textarea, max_length=1000)