import datetime as dt
import datetime

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .cards import cards

from .forms import (
    LoginForm,
    NumbersForm,
    QuestionnaireForm,
    RegistrationForm,
    YearForm,
    ContactForm,
)
from .models import Card, Tag, QuestionnaireResponse, Contact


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