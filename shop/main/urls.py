from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about', views.about, name='about'),
    path('questions/', views.questions, name='questions'),
    path('login/', views.login, name='login'),
    path('numbers/', views.numbers, name='numbers'),
    path('registration/', views.registration, name='registration'),
    path('programmer-day/', views.programmer_day, name='programmer_day'),
    path('card/<int:id>', views.get_card, name='card'),
    path('search', views.get_card_by_title, name='search'),
    path('create', views.create_card, name='create'),
    path('test_create', views.test_create, name='test_create'),
]