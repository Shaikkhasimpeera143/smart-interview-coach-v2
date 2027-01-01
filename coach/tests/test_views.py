"""Full Django integration suite (Gemini is mocked; no external calls)."""
import json
from unittest.mock import patch
from django.test import Client, SimpleTestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .test_rules import synthetic_pdf, TEXT
from coach import gemini

def setup(**extra):
    return dict(track="mixed",program="Python",language="en",level="beginner",count="5",**extra)

class PageTests(SimpleTestCase):
    def test_pages(self):
        for route in ("home","practice","dashboard","resume","about"):
            self.assertEqual(self.client.get(reverse("coach:"+route)).status_code,200)
    def test_setup(self):
        response=self.client.post(reverse("coach:practice"),setup())
        config=response.context["config"]
        self.assertEqual(len(config["questions"]),5)
        self.assertTrue(config["questions"][0]["token"])
    def test_invalid_setup(self):
        data=setup();data["program"]="Unknown";data["count"]="50"
        response=self.client.post(reverse("coach:practice"),data)
        self.assertTrue(response.context["form"].errors)
    def test_extract_local(self):
        file=SimpleUploadedFile("synthetic.pdf",synthetic_pdf(TEXT.splitlines()),content_type="application/pdf")
        with patch("coach.gemini.generate") as call:
            response=self.client.post(reverse("coach:resume"),{"action":"extract","pdf":file})
            self.assertContains(response,"Zephyr Orchard Sensor");call.assert_not_called()
    def test_resume_requires_consent(self):
        with patch("coach.gemini.generate") as call:
            r=self.client.post(reverse("coach:resume"),setup(action="gemini",resume=TEXT))
            self.assertContains(r,"Explicit consent");call.assert_not_called()
    def test_resume_fallback(self):
        with patch("coach.gemini.generate",side_effect=gemini.GeminiError("quota reached")) as call:
            r=self.client.post(reverse("coach:resume"),setup(action="gemini",resume=TEXT,consent="on"))
            self.assertEqual(r.context["config"]["question_source"],"Local fallback · resume follow-up")
            self.assertContains(r,"quota reached");call.assert_called_once()
            self.assertNotIn(TEXT,r.content.decode())
    def test_gemini_resume_success(self):
        rows=[{"question":f"Explain choice {i} for the sensor project.","evidence":"Zephyr Orchard Sensor",
               "category":["hr","technical","coding"][i%3],"concepts":["sensor","test","validation"],"tip":"Provide an example."}
              for i in range(5)]
        with patch("coach.gemini.generate",return_value={"questions":rows}):
            r=self.client.post(reverse("coach:resume"),setup(action="gemini",resume=TEXT,consent="on"))
            self.assertEqual(r.context["config"]["question_source"],"Gemini · resume-grounded")
            self.assertEqual(len(r.context["config"]["questions"]),5)

class FeedbackTests(SimpleTestCase):
    def setUp(self):
        self.url=reverse("coach:feedback")
        r=self.client.post(reverse("coach:practice"),setup())
        self.token=r.context["config"]["questions"][0]["token"]
    def post(self,**extra):
        data={"question_token":self.token,"answer":"My example: I worked on a project.","mode":"local"}
        data.update(extra)
        return self.client.post(self.url,json.dumps(data),content_type="application/json")
    def test_local_and_skip_no_ai(self):
        with patch("coach.gemini.generate") as call:
            self.assertEqual(self.post().json()["source"],"Local rubric")
            self.assertEqual(self.post(answer="",mode="gemini",consent=True).json()["score"],0)
            call.assert_not_called()
    def test_bad_token_and_consent(self):
        self.assertEqual(self.post(question_token="bad").status_code,400)
        with patch("coach.gemini.generate") as call:
            self.assertEqual(self.post(mode="gemini",consent="true").status_code,400);call.assert_not_called()
    def test_gemini_answer_failure(self):
        with patch("coach.gemini.generate",side_effect=gemini.GeminiError("quota reached")):
            r=self.post(mode="gemini",consent=True).json()
            self.assertEqual(r["source"],"Local fallback")
            self.assertIn("quota reached",r["message"])
    def test_gemini_answer_success(self):
        with patch("coach.gemini.generate",return_value={"points":[40,20,10],"strengths":["Good"],"improvements":["Improve"],"tip":"Practice"}):
            r=self.post(mode="gemini",consent=True).json()
            self.assertEqual(r["source"],"Gemini");self.assertEqual(r["score"],70)
    def test_csrf(self):
        client=Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url,"{}",content_type="application/json").status_code,403)
