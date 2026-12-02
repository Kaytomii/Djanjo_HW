from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def create_library_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    readers = Group.objects.create(name="Readers")
    librarians = Group.objects.create(name="Librarians")

    view_book = Permission.objects.filter(
        codename="view_book",
        content_type__app_label="main",
    ).first()
    if view_book:
        readers.permissions.add(view_book)
        librarians.permissions.add(view_book)


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0006_contact"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Book",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200)),
                ("author", models.CharField(max_length=200)),
                ("publication_year", models.PositiveIntegerField()),
                ("genre", models.CharField(max_length=100)),
                ("publisher", models.CharField(max_length=150)),
                ("is_available", models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name="Reader",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("first_name", models.CharField(max_length=50)),
                ("last_name", models.CharField(max_length=50)),
                ("phone", models.CharField(max_length=30)),
                ("email", models.EmailField(max_length=254)),
                ("registration_date", models.DateField(auto_now_add=True)),
                ("user", models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="reader_profile", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="BorrowRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("borrowed_at", models.DateField(auto_now_add=True)),
                ("returned_at", models.DateField(blank=True, null=True)),
                ("book", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="borrow_records", to="main.book")),
                ("reader", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="borrow_records", to="main.reader")),
            ],
        ),
        migrations.AddField(
            model_name="reader",
            name="books",
            field=models.ManyToManyField(blank=True, related_name="readers", through="main.BorrowRecord", to="main.book"),
        ),
        migrations.RunPython(create_library_groups),
    ]
