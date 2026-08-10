"""
Views for the assignment app.

Web pages use one plain function per operation (Function-Based Views, FBVs)
so each action is easy to read and follow.

The REST API uses a DRF ViewSet + router instead — the standard best-practice
pattern for CRUD endpoints. One class defines all the operations, and the
router generates every standard endpoint URL automatically.
"""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import status, viewsets
from rest_framework.response import Response

from .forms import AssignmentForm
from .models import Assignment
from .serializers import AssignmentSerializer

# ------------------------------------------------------------------
# Web pages
# ------------------------------------------------------------------


def assignment_list(request):
    """Show every assignment in a table (this is the home page)."""
    assignments = Assignment.objects.all()  # already ordered by -created_at (see Meta)
    return render(
        request,
        "assignment/list.html",
        {"assignments": assignments},
    )


def assignment_create(request):
    """Show a blank form, or save a new assignment when the form is submitted."""
    form = AssignmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        assignment = form.save()
        messages.success(request, f'Assignment "{assignment.title}" created.')
        return redirect("assignment:detail", pk=assignment.pk)
    return render(
        request,
        "assignment/form.html",
        {
            "form": form,
            "heading": "New Assignment",
            "subtitle": "Fill in the details below and press Create.",
            "submit_label": "Create Assignment",
        },
    )


def assignment_detail(request, pk):
    """Show one assignment with all of its fields."""
    assignment = get_object_or_404(Assignment, pk=pk)
    return render(request, "assignment/detail.html", {"assignment": assignment})


def assignment_update(request, pk):
    """Show a pre-filled form, or save the changes when the form is submitted."""
    assignment = get_object_or_404(Assignment, pk=pk)
    form = AssignmentForm(request.POST or None, instance=assignment)
    if request.method == "POST" and form.is_valid():
        assignment = form.save()
        messages.success(request, f'Assignment "{assignment.title}" updated.')
        return redirect("assignment:detail", pk=assignment.pk)
    return render(
        request,
        "assignment/form.html",
        {
            "form": form,
            "heading": f"Edit: {assignment.title}",
            "subtitle": "Update the details below and press Save.",
            "submit_label": "Save Changes",
        },
    )


def assignment_delete(request, pk):
    """Ask for confirmation on GET, then delete on POST."""
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.method == "POST":
        assignment.delete()
        messages.success(request, f'Assignment "{assignment.title}" deleted.')
        return redirect("assignment:list")
    return render(request, "assignment/confirm_delete.html", {"assignment": assignment})


# ------------------------------------------------------------------
# REST API (JSON)
# ------------------------------------------------------------------


class AssignmentViewSet(viewsets.GenericViewSet):
    """
    The complete CRUD API for assignments, written out explicitly.

    GET    /api/assignments/          -> list all
    POST   /api/assignments/          -> create one
    GET    /api/assignments/{id}/     -> fetch one
    PUT    /api/assignments/{id}/     -> fully replace one
    PATCH  /api/assignments/{id}/     -> partially update one
    DELETE /api/assignments/{id}/     -> delete one
    """

    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer

    # GET /assignments/
    def list(self, request):
        """Return every assignment."""
        assignments = Assignment.objects.all()
        serializer = AssignmentSerializer(assignments, many=True)
        return Response(serializer.data)

    # GET /assignments/1/
    def retrieve(self, request, pk=None):
        """Return a single assignment by id."""
        try:
            assignment = Assignment.objects.get(pk=pk)
        except Assignment.DoesNotExist:
            return Response(
                {"detail": "Assignment not found"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AssignmentSerializer(assignment)
        return Response(serializer.data)

    # POST /assignments/
    def create(self, request):
        """Create a new assignment."""
        serializer = AssignmentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PUT /assignments/1/
    def update(self, request, pk=None):
        """Fully replace an assignment."""
        try:
            assignment = Assignment.objects.get(pk=pk)
        except Assignment.DoesNotExist:
            return Response(
                {"detail": "Assignment not found"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AssignmentSerializer(assignment, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PATCH /assignments/1/
    def partial_update(self, request, pk=None):
        """Partially update an assignment."""
        try:
            assignment = Assignment.objects.get(pk=pk)
        except Assignment.DoesNotExist:
            return Response(
                {"detail": "Assignment not found"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = AssignmentSerializer(assignment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE /assignments/1/
    def destroy(self, request, pk=None):
        """Delete an assignment."""
        try:
            assignment = Assignment.objects.get(pk=pk)
        except Assignment.DoesNotExist:
            return Response(
                {"detail": "Assignment not found"},
                status=status.HTTP_404_NOT_FOUND,
            )
        assignment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
