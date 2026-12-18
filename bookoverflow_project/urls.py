from django.urls import path

from bookoverflow import views

urlpatterns = [
    path("BookOverflow/suggestion", views.suggestion),
]
