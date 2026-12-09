import django.db.models.deletion
from django.db import migrations, models


def add_poem_catalog(apps, schema_editor):
    PoemAuthor = apps.get_model("main", "PoemAuthor")
    PoemTheme = apps.get_model("main", "PoemTheme")
    Poem = apps.get_model("main", "Poem")

    poems = [
        (
            "Avery Lane",
            "avery-lane",
            "Hope",
            "hope",
            "First Light",
            "The morning lifts the quiet blue,\nA window fills with something new.\nOne gentle step, one open door,\nThe day is wider than before.",
        ),
        (
            "Avery Lane",
            "avery-lane",
            "Life",
            "life",
            "The Turning Path",
            "The road bends softly through the trees,\nAnd carries questions on the breeze.\nWe learn the way by moving on,\nAnd find new ground beyond the dawn.",
        ),
        (
            "Morgan Ellis",
            "morgan-ellis",
            "Creativity",
            "creativity",
            "The Unwritten Page",
            "A blank page waits beneath the light,\nA thought takes shape and learns to write.\nEach line becomes a place to start,\nA small bright map drawn from the heart.",
        ),
        (
            "Morgan Ellis",
            "morgan-ellis",
            "Life",
            "life",
            "Small Beginnings",
            "A seed is small, a promise too,\nYet both can change the world they knew.\nGive time and care to what you sow,\nAnd watch a patient garden grow.",
        ),
        (
            "Riley Hart",
            "riley-hart",
            "Love",
            "love",
            "A Shared Window",
            "Two cups of tea, the evening rain,\nA familiar laugh, a bright refrain.\nThe ordinary, warmly known,\nCan make a crowded world feel home.",
        ),
        (
            "Riley Hart",
            "riley-hart",
            "Hope",
            "hope",
            "After the Rain",
            "The clouds move on beyond the hill,\nThe fields grow bright, the air grows still.\nA silver drop on every leaf\nMakes room for wonder after grief.",
        ),
    ]

    for author_name, author_slug, theme_name, theme_slug, title, text in poems:
        author, _ = PoemAuthor.objects.get_or_create(
            slug=author_slug,
            defaults={"name": author_name},
        )
        theme, _ = PoemTheme.objects.get_or_create(
            slug=theme_slug,
            defaults={"name": theme_name},
        )
        Poem.objects.get_or_create(
            title=title,
            author=author,
            theme=theme,
            defaults={"text": text},
        )


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0009_category'),
    ]

    operations = [
        migrations.CreateModel(
            name='PoemAuthor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('slug', models.SlugField(max_length=120, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='PoemTheme',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('slug', models.SlugField(max_length=120, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Poem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=150)),
                ('text', models.TextField()),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='poems', to='main.poemauthor')),
                ('theme', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='poems', to='main.poemtheme')),
            ],
        ),
        migrations.RunPython(add_poem_catalog, migrations.RunPython.noop),
    ]
