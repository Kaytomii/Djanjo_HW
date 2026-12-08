import datetime as dt
import datetime
import json
import os
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import URLError

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .cards import cards

from .forms import (
    LoginForm,
    NumbersForm,
    QuestionnaireForm,
    RegistrationForm,
    YearForm,
    ContactForm,
    ReaderRegistrationForm,
    BuyerForm,
    ProductForm,
    SaleForm,
    SellerForm,
    AccountNameForm,
    InterfacePreferencesForm,
)
from .models import (
    Book,
    Buyer,
    BorrowRecord,
    Card,
    Contact,
    Product,
    QuestionnaireResponse,
    Reader,
    Sale,
    Seller,
    Tag,
    Category,
)
from .serializers import CategorySerializer


# Create your views here.


#http://127.0.0.1:8000
def home(request: HttpRequest) -> HttpResponse:
    #return HttpResponse("Hello World")
    return render(request, 'main/index.html', {'cards':cards})


# параметри url/id   url/title   rozetka.ua/tv
# query params       rozetka.ua?title=tv&start_price=3400&end_price=100000
#

def get_card(request: HttpRequest, id: int) -> HttpResponse:

    if request.GET.get('title'):
        title = request.GET.get('title')
    if id>0 and id<=len(cards):
        return render(request, 'main/card.html', {
            'card':cards[id-1],
            'title':f'{title if title else "Card "+id}'
        })
    else:
        return HttpResponse("Not Found")

def get_card_by_title(request: HttpRequest) -> HttpResponse:
    title = None
    if request.method=='GET' and  request.GET.get('title'):
        title = request.GET.get('title')

    elif request.method=='POST':
        title = request.POST.get('title')
    if title is not None:
        return JsonResponse({'title': title})
    else:
        return HttpResponse("Not Found")

def about(request: HttpRequest) -> HttpResponse:
    #return HttpResponse("Hello World")
    text = 'Це сторінка про Нас. Це точно ця сторінка'
    frameworks = []
    return render(request, 'main/about.html',
                  {'text': text, 'frameworks': frameworks, 'cards':cards,
                   'data':[1,2,105,102,7,10,100]}  )


def questions(request: HttpRequest) -> HttpResponse:
    form = QuestionnaireForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        # Зберігаємо відповіді лише після успішної перевірки всіх полів.
        QuestionnaireResponse.objects.create(**form.cleaned_data)
        messages.success(request, 'Дякуємо! Ваші відповіді збережено.')
        form = QuestionnaireForm()
    return render(request, 'main/questions.html', {'form': form})


def create_card(request: HttpRequest) -> JsonResponse:
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        #TODO:image.name поміняти при збережені (add datetime, uuid)
        #TODO:перевірити чи дійсно це малюнок за ext і розмір
        # print(image.name, image.size)
        # print(title,description,image)
        card = Card(
            title=title,
            description=description,
            image=image,
            created_at=dt.datetime.now(),
            )
        card.save()
    return JsonResponse({'message':'ok'})
#TODO: Створити модель User (повинна містити поле avatar)
#Додати можливість при реєстрації користувача завантажити
#його аватар
#Роботу з моделлю винести в окремий сервіс


def test_create(_request: HttpRequest) -> HttpResponse:
    card = Card(
        title='test card',
        description='test description',
        image='test_image.png',
        created_at=dt.datetime.now(),
    )
    card.save()
    tag = Tag.objects.create(
        name='test_tag',
    )
    card.tags.add(tag)

    return HttpResponse("ok")


def login(request: HttpRequest) -> HttpResponse:
    users = {
        "admin": {"password": "admin123", "access": "Адміністратор"},
        "user": {"password": "user123", "access": "Користувач"},
    }
    form = LoginForm(request.POST or None)
    result = None

    if request.method == "POST" and form.is_valid():
        login_name = form.cleaned_data["login"]
        password = form.cleaned_data["password"]
        account = users.get(login_name)
        if account and account["password"] == password:
            result = f"Вітаємо, {login_name}! Рівень доступу: {account['access']}."
        else:
            result = "Неправильний логін або пароль."

    return render(request, "main/login.html", {"form": form, "result": result})


def numbers(request: HttpRequest) -> HttpResponse:
    form = NumbersForm(request.POST or None)
    result = None

    if request.method == "POST" and form.is_valid():
        numbers = [
            form.cleaned_data["number1"],
            form.cleaned_data["number2"],
            form.cleaned_data["number3"],
        ]
        operation = form.cleaned_data["operation"]
        if operation == "min":
            result = min(numbers)
        elif operation == "max":
            result = max(numbers)
        else:
            result = sum(numbers) / 3

    return render(request, "main/numbers.html", {"form": form, "result": result})


def registration(request: HttpRequest) -> HttpResponse:
    form = RegistrationForm(request.POST or None)
    data = None

    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        data["subscribe"] = "Так" if data["subscribe"] else "Ні"

    return render(request, "main/registration.html", {"form": form, "data": data})


def programmer_day(request: HttpRequest) -> HttpResponse:
    form = YearForm(request.POST or None)
    result = None

    if request.method == "POST" and form.is_valid():
        year = form.cleaned_data["year"]
        try:
            day = datetime.date(year, 1, 1) + datetime.timedelta(days=255)
            weekdays = [
                "понеділок",
                "вівторок",
                "середа",
                "четвер",
                "п'ятниця",
                "субота",
                "неділя",
            ]
            result = f"{day.day} вересня ({weekdays[day.weekday()]})"
        except (ValueError, OverflowError):
            form.add_error("year", "Введіть коректний рік.")

    return render(request, "main/programmer_day.html", {"form": form, "result": result})


COUNTRYLAYER_API = "https://api.apilayer.net/countrylayer/v2"


def get_api_data(path):
    try:
        access_key = os.getenv("COUNTRYLAYER_API_KEY")
        separator = "&" if "?" in path else "?"
        url = f"{COUNTRYLAYER_API}/{path}{separator}access_key={access_key}"
        request = Request(
            url,
        )
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return payload
    except (URLError, TimeoutError, json.JSONDecodeError):
        return None


def countries(request: HttpRequest) -> HttpResponse:
    country_list = get_api_data("all")
    if country_list is None:
        country_list = []
    if isinstance(country_list, dict):
        country_list = []
    country_list = sorted(
        country_list,
        key=lambda country: country["name"],
    )
    return render(request, "main/countries.html", {"countries": country_list})


def country_detail(request: HttpRequest, code: str) -> HttpResponse:
    data = get_api_data("all")
    country = None
    if isinstance(data, list):
        country = next(
            (item for item in data if item.get("alpha3Code", "").upper() == code.upper()),
            None,
        )
    return render(request, "main/country_detail.html", {"country": country})


def regions(request: HttpRequest) -> HttpResponse:
    data = get_api_data("all")
    region_names = sorted({
        country["region"]
        for country in data or []
        if isinstance(country, dict) and country.get("region")
    })
    return render(request, "main/regions.html", {"regions": region_names})


def region_detail(request: HttpRequest, region: str) -> HttpResponse:
    data = get_api_data("all")
    country_list = []
    if isinstance(data, list):
        country_list = [
            item
            for item in data
            if item.get("region", "").lower() == region.lower()
        ]
    if not isinstance(country_list, list):
        country_list = []
    subregions = sorted({
        country["subregion"]
        for country in country_list
        if country.get("subregion")
    })
    return render(
        request,
        "main/region_detail.html",
        {
            "region": region,
            "countries": country_list,
            "subregions": subregions,
        },
    )


def capital_detail(request: HttpRequest, capital: str) -> HttpResponse:
    all_countries = get_api_data("all")
    data = []
    if isinstance(all_countries, list):
        data = [
            item
            for item in all_countries
            if item.get("capital", "").lower() == capital.lower()
        ]
    return render(request, "main/capital_detail.html", {"capital": capital, "countries": data})


def countries_by_language(request: HttpRequest) -> HttpResponse:
    all_countries = get_api_data("all")
    if not isinstance(all_countries, list):
        all_countries = []

    languages = {}
    for country in all_countries:
        for language in country.get("languages", []):
            code = language.get("iso639_1")
            name = language.get("name")
            if code and name:
                languages.setdefault(code, name)

    selected_code = request.GET.get("language")
    selected_name = languages.get(selected_code)
    country_list = []
    if selected_code:
        country_list = [
            country
            for country in all_countries
            if any(language.get("iso639_1") == selected_code for language in country.get("languages", []))
        ]
        country_list.sort(key=lambda country: country["name"])

    return render(
        request,
        "main/languages.html",
        {
            "languages": sorted(languages.items(), key=lambda item: item[1]),
            "selected_code": selected_code,
            "selected_name": selected_name,
            "countries": country_list,
        },
    )


def contacts(request: HttpRequest) -> HttpResponse:
    search = request.GET.get("search", "")
    contacts = Contact.objects.all()
    if search:
        contacts = contacts.filter(
            Q(first_name__icontains=search) | Q(last_name__icontains=search)
        )
    return render(
        request,
        "main/contacts.html",
        {"contacts": contacts, "search": search},
    )


def add_contact(request: HttpRequest) -> HttpResponse:
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("contacts")
    return render(request, "main/contact_form.html", {"form": form, "title": "Додати контакт"})


def edit_contact(request: HttpRequest, contact_id: int) -> HttpResponse:
    contact = get_object_or_404(Contact, id=contact_id)
    form = ContactForm(request.POST or None, instance=contact)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("contacts")
    return render(request, "main/contact_form.html", {"form": form, "title": "Змінити контакт"})


def delete_contact(request: HttpRequest, contact_id: int) -> HttpResponse:
    contact = get_object_or_404(Contact, id=contact_id)
    if request.method == "POST":
        contact.delete()
        return redirect("contacts")
    return render(request, "main/contact_delete.html", {"contact": contact})


def django_login(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("library_books")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        auth_login(request, form.get_user())
        return redirect("library_books")
    return render(request, "main/auth_login.html", {"form": form})


def django_logout(request: HttpRequest) -> HttpResponse:
    auth_logout(request)
    return redirect("django_login")


def reader_register(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("library_books")
    form = ReaderRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Reader.objects.create(
            user=user,
            first_name=form.cleaned_data["first_name"],
            last_name=form.cleaned_data["last_name"],
            phone=form.cleaned_data["phone"],
            email=form.cleaned_data["email"],
        )
        reader_group, _ = Group.objects.get_or_create(name="Readers")
        user.groups.add(reader_group)
        auth_login(request, user)
        return redirect("library_books")
    return render(request, "main/reader_register.html", {"form": form})


@login_required
def library_books(request: HttpRequest) -> HttpResponse:
    mode = request.GET.get("mode", "all")
    books = Book.objects.all()
    if mode == "available":
        books = books.filter(is_available=True)
    return render(
        request,
        "main/library_books.html",
        {"books": books, "mode": mode},
    )


def can_manage_library(user):
    return user.is_authenticated and (
        user.is_staff or user.is_superuser or user.groups.filter(name="Librarians").exists()
    )


@user_passes_test(can_manage_library)
def library_readers(request: HttpRequest) -> HttpResponse:
    readers = Reader.objects.select_related("user").prefetch_related("borrow_records__book")
    return render(request, "main/library_readers.html", {"readers": readers})


@user_passes_test(can_manage_library)
def reader_borrowed_books(request: HttpRequest, reader_id: int) -> HttpResponse:
    reader = get_object_or_404(Reader, id=reader_id)
    borrow_records = reader.borrow_records.select_related("book").order_by("-borrowed_at")
    return render(
        request,
        "main/reader_borrowed_books.html",
        {"reader": reader, "borrow_records": borrow_records},
    )


def sales(request: HttpRequest) -> HttpResponse:
    sale_list = Sale.objects.select_related("buyer", "seller", "product").order_by("-sold_at")
    return render(request, "main/sales.html", {"sales": sale_list})


def buyers(request: HttpRequest) -> HttpResponse:
    return render(request, "main/buyers.html", {"buyers": Buyer.objects.all()})


def sellers(request: HttpRequest) -> HttpResponse:
    return render(request, "main/sellers.html", {"sellers": Seller.objects.all()})


def products(request: HttpRequest) -> HttpResponse:
    return render(request, "main/products.html", {"products": Product.objects.all()})


def add_buyer(request: HttpRequest) -> HttpResponse:
    form = BuyerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("buyers")
    return render(request, "main/business_form.html", {"form": form, "title": "Add buyer"})


def add_seller(request: HttpRequest) -> HttpResponse:
    form = SellerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("sellers")
    return render(request, "main/business_form.html", {"form": form, "title": "Add seller"})


def add_product(request: HttpRequest) -> HttpResponse:
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("products")
    return render(request, "main/business_form.html", {"form": form, "title": "Add product"})


def add_sale(request: HttpRequest) -> HttpResponse:
    form = SaleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("sales")
    return render(request, "main/business_form.html", {"form": form, "title": "Record sale"})


def rules(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        response = redirect("home")
        response.set_cookie(
            "accepted_rules",
            "1",
            max_age=365 * 24 * 60 * 60,
            httponly=True,
            samesite="Lax",
        )
        return response
    return render(
        request,
        "main/rules.html",
        {"language": request.COOKIES.get("language", "uk")},
    )


def account(request: HttpRequest) -> HttpResponse:
    return render(
        request,
        "main/account.html",
        {
            "name_form": AccountNameForm(),
            "preferences_form": InterfacePreferencesForm(
                initial={
                    "theme": request.COOKIES.get("theme", "light"),
                    "language": request.COOKIES.get("language", "uk"),
                }
            ),
            "name": request.COOKIES.get("account_name", ""),
            "language": request.COOKIES.get("language", "uk"),
            "theme": request.COOKIES.get("theme", "light"),
        },
    )


def save_account_name(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return redirect("account")

    form = AccountNameForm(request.POST)
    if not form.is_valid():
        return render(
            request,
            "main/account.html",
            {
                "name_form": form,
                "preferences_form": InterfacePreferencesForm(
                    initial={
                        "theme": request.COOKIES.get("theme", "light"),
                        "language": request.COOKIES.get("language", "uk"),
                    }
                ),
                "name": request.COOKIES.get("account_name", ""),
                "language": request.COOKIES.get("language", "uk"),
                "theme": request.COOKIES.get("theme", "light"),
            },
        )

    response = redirect("account")
    response.set_cookie(
        "account_name",
        form.cleaned_data["name"].strip(),
        max_age=7 * 24 * 60 * 60,
        httponly=True,
        samesite="Lax",
    )
    return response


def clear_account_name(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return redirect("account")
    response = redirect("account")
    response.delete_cookie("account_name", samesite="Lax")
    return response


def save_preferences(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return redirect("account")

    form = InterfacePreferencesForm(request.POST)
    if form.is_valid():
        response = redirect("account")
        response.set_cookie(
            "theme",
            form.cleaned_data["theme"],
            max_age=365 * 24 * 60 * 60,
            httponly=True,
            samesite="Lax",
        )
        response.set_cookie(
            "language",
            form.cleaned_data["language"],
            max_age=365 * 24 * 60 * 60,
            httponly=True,
            samesite="Lax",
        )
        return response
    return render(
        request,
        "main/account.html",
        {
            "name_form": AccountNameForm(),
            "preferences_form": form,
            "name": request.COOKIES.get("account_name", ""),
            "language": request.COOKIES.get("language", "uk"),
            "theme": request.COOKIES.get("theme", "light"),
        },
    )


def statistics(request: HttpRequest) -> HttpResponse:
    try:
        visit_count = max(0, int(request.COOKIES.get("visit_count", "0"))) + 1
    except (TypeError, ValueError):
        visit_count = 0

    return render(
        request,
        "main/statistics.html",
        {
            "name": request.COOKIES.get("account_name", ""),
            "visit_count": visit_count,
            "theme": request.COOKIES.get("theme", "light"),
            "language": request.COOKIES.get("language", "uk"),
            "last_visit": request.COOKIES.get("last_visit", ""),
        },
    )


class CategoryAPIView(APIView):
    def get(self, request, category_id=None):
        if category_id is None:
            categories = Category.objects.all()
            serializer = CategorySerializer(categories, many=True)
            return Response(serializer.data)

        category = get_object_or_404(Category, id=category_id)
        serializer = CategorySerializer(category)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, category_id):
        category = get_object_or_404(Category, id=category_id)
        serializer = CategorySerializer(category, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, category_id):
        category = get_object_or_404(Category, id=category_id)
        serializer = CategorySerializer(category, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, category_id):
        category = get_object_or_404(Category, id=category_id)
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)