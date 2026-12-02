from django.contrib import admin

from main.models import (
    Book,
    BorrowRecord,
    Card,
    Contact,
    QuestionnaireResponse,
    Reader,
)

# Register your models here.
admin.site.register(Card)
admin.site.register(QuestionnaireResponse)
admin.site.register(Contact)
admin.site.register(Book)
admin.site.register(Reader)
admin.site.register(BorrowRecord)