"""
Forms for the web pages.

(Note: the REST API uses serializers instead of forms — see serializers.py.)
"""

from django import forms

from .models import Assignment


class AssignmentForm(forms.ModelForm):
    """Create or edit an assignment from the browser."""

    class Meta:
        model = Assignment
        fields = ["title", "course", "description", "due_date", "status"]
