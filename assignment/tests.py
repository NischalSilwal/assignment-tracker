from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import Assignment


def make_assignment(**kwargs):
    """Small helper that creates an assignment with sensible defaults."""
    defaults = {
        "title": "Math homework",
        "course": "Math 101",
        "description": "Page 42, problems 1-10.",
        "due_date": date(2026, 12, 31),
    }
    defaults.update(kwargs)
    return Assignment.objects.create(**defaults)


class AssignmentModelTests(TestCase):
    def test_str_returns_the_title(self):
        assignment = make_assignment()
        self.assertEqual(str(assignment), "Math homework")

    def test_new_assignment_defaults_to_pending(self):
        assignment = make_assignment()
        self.assertEqual(assignment.status, Assignment.Status.PENDING)


class AssignmentApiTests(TestCase):
    """Tests for the REST API at /api/assignments/."""

    def setUp(self):
        self.assignment = make_assignment()
        self.list_url = reverse("assignment:assignment-api-list")
        self.detail_url = reverse(
            "assignment:assignment-api-detail", args=[self.assignment.pk]
        )

    def test_list_returns_all_assignments(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Math homework")

    def test_create_assignment(self):
        payload = {
            "title": "History essay",
            "course": "History 101",
            "description": "Write 500 words.",
            "due_date": "2026-11-30",
            "status": "In Progress",
        }
        response = self.client.post(
            self.list_url, payload, content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Assignment.objects.filter(title="History essay").exists())

    def test_create_rejects_invalid_data(self):
        response = self.client.post(
            self.list_url,
            {"title": "Missing due date"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_get_single_assignment(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.assignment.pk)

    def test_update_assignment(self):
        payload = {
            "title": "Math homework (revised)",
            "course": "Math 101",
            "description": "",
            "due_date": "2026-12-31",
            "status": "Completed",
        }
        response = self.client.put(
            self.detail_url, payload, content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.status, Assignment.Status.COMPLETED)

    def test_partial_update_assignment(self):
        response = self.client.patch(
            self.detail_url, {"status": "In Progress"}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.status, Assignment.Status.IN_PROGRESS)

    def test_get_missing_assignment_returns_404(self):
        url = reverse("assignment:assignment-api-detail", args=[999999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_delete_assignment(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Assignment.objects.filter(pk=self.assignment.pk).exists())


class AssignmentPageTests(TestCase):
    """Tests for the server-rendered web pages."""

    def setUp(self):
        self.assignment = make_assignment()

    def test_list_page_shows_assignments(self):
        response = self.client.get(reverse("assignment:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Math homework")

    def test_create_page_saves_a_new_assignment(self):
        response = self.client.post(
            reverse("assignment:create"),
            {
                "title": "Chemistry lab report",
                "course": "Chemistry 101",
                "description": "Results and conclusion.",
                "due_date": "2026-10-15",
                "status": "Pending",
            },
        )
        self.assertEqual(response.status_code, 302)  # redirects to the new detail page
        self.assertTrue(
            Assignment.objects.filter(title="Chemistry lab report").exists()
        )

    def test_detail_page_shows_fields(self):
        response = self.client.get(
            reverse("assignment:detail", args=[self.assignment.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Page 42, problems 1-10.")

    def test_update_page_saves_changes(self):
        url = reverse("assignment:update", args=[self.assignment.pk])
        response = self.client.post(
            url,
            {
                "title": "Renamed homework",
                "course": "Math 101",
                "description": "",
                "due_date": "2026-12-31",
                "status": "In Progress",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.title, "Renamed homework")

    def test_delete_page_removes_the_assignment(self):
        url = reverse("assignment:delete", args=[self.assignment.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Assignment.objects.filter(pk=self.assignment.pk).exists())
