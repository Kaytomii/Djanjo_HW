import random

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .api_serializers import (
    RandomNumberParametersSerializer,
    RandomNumberSetParametersSerializer,
)
from .models import Poem, PoemAuthor, PoemTheme
from .serializers import PoemAuthorSerializer, PoemSerializer, PoemThemeSerializer


FORTUNES = [
    "A small step today can open a new path tomorrow.",
    "Your patience is building something worthwhile.",
    "A kind word will travel further than you expect.",
    "Stay curious; a useful answer is close.",
    "The work you begin with care will reward you.",
]


class FortuneAPIView(APIView):
    def get(self, request):
        return Response({"fortune": random.choice(FORTUNES)})


class RandomNumberAPIView(APIView):
    def get(self, request):
        serializer = RandomNumberParametersSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        parameters = serializer.validated_data
        return Response(
            {
                "number": random.randint(parameters["minimum"], parameters["maximum"]),
                "minimum": parameters["minimum"],
                "maximum": parameters["maximum"],
            }
        )


class RandomNumberSetAPIView(APIView):
    def get(self, request):
        serializer = RandomNumberSetParametersSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        parameters = serializer.validated_data
        return Response(
            {
                "numbers": [
                    random.randint(parameters["minimum"], parameters["maximum"])
                    for _ in range(parameters["count"])
                ],
                "minimum": parameters["minimum"],
                "maximum": parameters["maximum"],
            }
        )


class RandomPoemAPIView(APIView):
    def get(self, request):
        poem = Poem.objects.select_related("author", "theme").order_by("?").first()
        if poem is None:
            return Response(
                {"detail": "No poems are available."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(PoemSerializer(poem).data)


class RandomPoemByAuthorAPIView(APIView):
    def get(self, request, author_slug):
        author = get_object_or_404(PoemAuthor, slug=author_slug)
        poem = (
            Poem.objects.filter(author=author)
            .select_related("author", "theme")
            .order_by("?")
            .first()
        )
        if poem is None:
            return Response(
                {"detail": "No poems are available for this author."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(PoemSerializer(poem).data)


class RandomPoemByThemeAPIView(APIView):
    def get(self, request, theme_slug):
        theme = get_object_or_404(PoemTheme, slug=theme_slug)
        poem = (
            Poem.objects.filter(theme=theme)
            .select_related("author", "theme")
            .order_by("?")
            .first()
        )
        if poem is None:
            return Response(
                {"detail": "No poems are available for this theme."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(PoemSerializer(poem).data)


class PoemAuthorsAPIView(APIView):
    def get(self, request):
        authors = PoemAuthor.objects.order_by("name")
        return Response(PoemAuthorSerializer(authors, many=True).data)


class PoemThemesAPIView(APIView):
    def get(self, request):
        themes = PoemTheme.objects.order_by("name")
        return Response(PoemThemeSerializer(themes, many=True).data)


class PoemTitlesByAuthorAPIView(APIView):
    def get(self, request, author_slug):
        author = get_object_or_404(PoemAuthor, slug=author_slug)
        titles = Poem.objects.filter(author=author).order_by("title").values_list("title", flat=True)
        return Response({"author": author.name, "titles": list(titles)})


class PoemTitlesByThemeAPIView(APIView):
    def get(self, request, theme_slug):
        theme = get_object_or_404(PoemTheme, slug=theme_slug)
        titles = Poem.objects.filter(theme=theme).order_by("title").values_list("title", flat=True)
        return Response({"theme": theme.name, "titles": list(titles)})
