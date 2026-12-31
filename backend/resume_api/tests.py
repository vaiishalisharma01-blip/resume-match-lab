from django.test import SimpleTestCase
from rest_framework.test import APIClient
from django.core.files.uploadedfile import SimpleUploadedFile
from .engine import analyze

class EngineTests(SimpleTestCase):
    def test_aliases_and_distinct_keywords(self):
        result = analyze("React.js, Python, Postgres, JavaScript", "Python React PostgreSQL Java")
        self.assertEqual(result["coverage"], 75)
        self.assertEqual(result["missing"], ["Java"])
        self.assertIn("PostgreSQL", result["matched"])

    def test_no_job_skills(self):
        self.assertIsNone(analyze("Python", "Excellent teammate")["coverage"])

    def test_repeated_keywords(self):
        self.assertEqual(analyze("Python", "Python Python Docker")["required_count"], 2)

    def test_cpp_token(self):
        self.assertIn("C++", analyze("C++", "C++ C#")["matched"])

    def test_unsupported_job_count(self):
        self.assertEqual(analyze("React", "Customer service")["required_count"], 0)

    def test_headings(self):
        data = analyze("Education\nExample University\nSkills\nPython\nhello@example.com", "Python")
        self.assertTrue(data["checklist"][1]["present"])
        self.assertTrue(data["checklist"][4]["present"])

class ApiTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health(self):
        self.assertEqual(self.client.get("/api/health/").status_code, 200)

    def test_analyze(self):
        r = self.client.post("/api/analyze/", {"resume": "Python Django", "job": "Python Django Docker"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["coverage"], 67)

    def test_missing_input(self):
        self.assertEqual(self.client.post("/api/analyze/", {"resume": "", "job": "Python"}, format="json").status_code, 400)

    def test_non_string(self):
        self.assertEqual(self.client.post("/api/analyze/", {"resume": ["Python"], "job": "Python"}, format="json").status_code, 400)

    def test_large_input(self):
        self.assertEqual(self.client.post("/api/analyze/", {"resume": "x" * 30001, "job": "Python"}, format="json").status_code, 400)

    def test_invalid_pdf(self):
        file = SimpleUploadedFile("bad.pdf", b"not a pdf", content_type="application/pdf")
        response = self.client.post("/api/analyze/", {"file": file, "job": "Python"}, format="multipart")
        self.assertEqual(response.status_code, 400)
