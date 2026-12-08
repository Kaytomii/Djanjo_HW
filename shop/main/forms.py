from django import forms

from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import Buyer, Contact, Product, QuestionnaireResponse, Sale, Seller


class QuestionnaireForm(forms.Form):
    # Поля форм перевіряють обов'язковість, формат і допустимі межі даних.
    full_name = forms.CharField(
        label="Ім'я та прізвище",
        max_length=100,
        error_messages={'required':'Треба заповнити це поле'},
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        label="Електронна пошта",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    age = forms.IntegerField(
        label="Вік",
        min_value=1,
        max_value=120,
        error_messages={'min_value':'Вік не може бути меньший за 1'},
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    topic = forms.ChoiceField(
        label="Тема питання",
        choices=QuestionnaireResponse.TOPIC_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    visit_date = forms.DateField(
        label="Бажана дата відповіді",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    rating = forms.IntegerField(
        label="Оцініть сайт від 1 до 10",
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 10}),
    )
    comment = forms.CharField(
        label="Ваше питання або коментар",
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 4}),
    )
    accepted_terms = forms.BooleanField(
        label="Погоджуюся на обробку наданих даних",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )


class LoginForm(forms.Form):
    login = forms.CharField(
        label="Логін",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )


class NumbersForm(forms.Form):
    number1 = forms.FloatField(
        label="Перше число",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "any"}),
    )
    number2 = forms.FloatField(
        label="Друге число",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "any"}),
    )
    number3 = forms.FloatField(
        label="Третє число",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "any"}),
    )
    operation = forms.ChoiceField(
        label="Операція",
        choices=[
            ("min", "Мінімум"),
            ("max", "Максимум"),
            ("average", "Середнє арифметичне"),
        ],
        widget=forms.RadioSelect,
    )


class RegistrationForm(forms.Form):
    first_name = forms.CharField(
        label="Ім'я",
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    last_name = forms.CharField(
        label="Прізвище",
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    age = forms.IntegerField(
        label="Вік",
        min_value=1,
        max_value=120,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    gender = forms.ChoiceField(
        label="Стать",
        choices=[("Чоловіча", "Чоловіча"), ("Жіноча", "Жіноча")],
        widget=forms.RadioSelect,
    )
    address = forms.CharField(
        label="Адреса для доставки",
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )
    subscribe = forms.BooleanField(
        label="Бажаєте підписатися на новини нашого інтернет-магазину?",
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )


class YearForm(forms.Form):
    year = forms.IntegerField(
        label="Рік",
        min_value=1,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["first_name", "last_name", "email", "phone", "notes"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class ReaderRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    phone = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class BuyerForm(forms.ModelForm):
    class Meta:
        model = Buyer
        fields = ["first_name", "last_name", "phone", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }


class SellerForm(forms.ModelForm):
    class Meta:
        model = Seller
        fields = ["first_name", "last_name", "phone", "email", "hired_at", "position"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "hired_at": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "position": forms.Select(attrs={"class": "form-select"}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ["buyer", "seller", "product", "sold_at", "amount"]
        widgets = {
            "buyer": forms.Select(attrs={"class": "form-select"}),
            "seller": forms.Select(attrs={"class": "form-select"}),
            "product": forms.Select(attrs={"class": "form-select"}),
            "sold_at": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "min": "0.01", "step": "0.01"}),
        }


class AccountNameForm(forms.Form):
    name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "given-name"}),
    )


class InterfacePreferencesForm(forms.Form):
    theme = forms.ChoiceField(
        choices=[("light", "Light"), ("dark", "Dark")],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    language = forms.ChoiceField(
        choices=[("uk", "Українська"), ("en", "English")],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
