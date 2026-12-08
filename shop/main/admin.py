from django.contrib import admin

from main.models import (
    Book,
    Buyer,
    BorrowRecord,
    Card,
    Category,
    Contact,
    QuestionnaireResponse,
    Reader,
    Product,
    Sale,
    Seller,
)

# Register your models here.
admin.site.register(Card)
admin.site.register(QuestionnaireResponse)
admin.site.register(Contact)
admin.site.register(Book)
admin.site.register(Reader)
admin.site.register(BorrowRecord)
admin.site.register(Buyer)
admin.site.register(Seller)
admin.site.register(Product)
admin.site.register(Sale)
admin.site.register(Category)