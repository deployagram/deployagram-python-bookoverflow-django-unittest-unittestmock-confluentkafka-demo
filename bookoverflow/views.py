from django.conf import settings
from django.http import JsonResponse

from bookoverflow import delivery
from bookoverflow.classic_books import fetch_random_book


def suggestion(request):
    """GET /BookOverflow/suggestion?email=...: a random book from ClassicBooks, published for the reader."""
    email = request.GET.get("email")
    if not email:
        return JsonResponse({"message": "The email parameter is required"}, status=400)
    try:
        book = fetch_random_book(settings.CLASSIC_BOOKS_URL)
    except Exception as error:  # reported to the caller, as the .NET service does
        return JsonResponse({"message": str(error)}, status=500)
    delivery.publish({"email": email, "suggestion": book})
    return JsonResponse(book)
