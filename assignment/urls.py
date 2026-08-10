"""
URLs for the assignment app.

The app_name lets templates and code refer to each route by name,
for example: {% url "assignment:detail" assignment.pk %}

The REST API is registered with DRF's DefaultRouter, which automatically
builds all of the standard CRUD endpoints from the ViewSet:

    /api/assignments/       -> list, create
    /api/assignments/<pk>/  -> retrieve, update, partial_update, destroy
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "assignment"

# The router generates the API endpoints and the browsable API root.
router = DefaultRouter()
router.register("assignments", views.AssignmentViewSet, basename="assignment-api")

urlpatterns = [
    # ---- Web pages --------------------------------------------------
    path("", views.assignment_list, name="list"),
    path("assignments/new/", views.assignment_create, name="create"),
    path("assignments/<int:pk>/", views.assignment_detail, name="detail"),
    path("assignments/<int:pk>/edit/", views.assignment_update, name="update"),
    path("assignments/<int:pk>/delete/", views.assignment_delete, name="delete"),
    # ---- REST API ---------------------------------------------------
    # Mounted under api/ so the router's API root page lives at /api/
    path("api/", include(router.urls)),
]
