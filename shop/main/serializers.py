from rest_framework import serializers

from .models import Category, Poem, PoemAuthor, PoemTheme


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]
        read_only_fields = ["id"]


class PoemSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.name", read_only=True)
    theme = serializers.CharField(source="theme.name", read_only=True)

    class Meta:
        model = Poem
        fields = ["id", "title", "text", "author", "theme"]


class PoemAuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = PoemAuthor
        fields = ["name", "slug"]


class PoemThemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PoemTheme
        fields = ["name", "slug"]
