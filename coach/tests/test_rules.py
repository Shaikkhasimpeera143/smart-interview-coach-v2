"""Dependency-free or already installed pypdf tests."""
import io
import importlib.util
import shutil
import json
import os
import unittest
from unittest.mock import patch, Mock
from urllib.error import HTTPError
from coach.questions import LANGUAGES, LEVELS, BY_ID
from coach.bank import TRACKS, PROGRAMMING, COUNTS, select_questions
from coach.feedback import evaluate
from coach.resume import extract_pdf, local_resume_questions, ai_resume_questions, ResumeError
from coach import gemini
from coach.ai_feedback import ai_feedback

# Minimal syntactically valid synthetic PDF; no reportlab dependency and no personal data.
def synthetic_pdf(lines):
    escaped=[s.replace("\\","\\\\").replace("(","\\(").replace(")","\\)") for s in lines]
    stream="BT /F1 12 Tf 50 750 Td "+ " Tj 0 -18 Td ".join("("+s+")" for s in escaped)+" Tj ET"
    content=stream.encode("ascii")
    objects=[
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length "+str(len(content)).encode()+b" >>\nstream\n"+content+b"\nendstream",
    ]
    pdf=bytearray(b"%PDF-1.4\n")
    offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(pdf));pdf.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
    xref=len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]: pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(pdf)

TEXT="Project: Zephyr Orchard Sensor\nBuilt a custom irrigation telemetry parser with Rust and SQLite\nReduced false alarms by validating sensor thresholds"
ENV={"GEMINI_ENABLED":"1","GEMINI_FREE_TIER_CONFIRMATION":gemini.FREE_CONFIRMATION,"GEMINI_API_KEY":"synthetic-test-key-not-real"}

class BankTests(unittest.TestCase):
    def test_all_144_combinations(self):
        for track in TRACKS:
            for level in LEVELS:
                for program in PROGRAMMING:
                    for count in COUNTS:
                        questions=select_questions(track,level,count,program)
                        self.assertEqual(len(questions),count)
                        self.assertEqual(len({q.id for q in questions}),count)
                        for q in questions:
                            self.assertEqual(q.level,level)
                            self.assertEqual(set(q.prompts),set(LANGUAGES))
                            self.assertEqual(len(q.concepts),3)
                            self.assertEqual(q.track,track) if track!="mixed" else None
                            self.assertEqual(evaluate(q,"")["score"],0)
                        if track=="mixed": self.assertEqual({q.track for q in questions},{"hr","technical","coding"})
    def test_program_language_changes_tasks(self):
        for level in LEVELS:
            for track in ("coding","technical"):
                prompts={select_questions(track,level,5,p)[0].prompts["en"] for p in PROGRAMMING}
                self.assertEqual(len(prompts),6)
    def test_invalid(self):
        for args in [("fake","beginner",5,"Python"),("hr","advanced",4,"Java"),("coding","beginner",10,"Rust")]:
            with self.assertRaises(ValueError):select_questions(*args)

class FeedbackTests(unittest.TestCase):
    def test_local_points(self):
        result=evaluate(BY_ID["tb3"],"A unique record prevents duplicate entries because each student has a distinct identifier. For example, a student ID identifies a specific record in the database.")
        self.assertEqual(result["score"],100)
        self.assertEqual([c["points"] for c in result["components"]],[60,25,15])
    def test_bounds_and_repeated_alias(self):
        result=evaluate(BY_ID["tb3"],"unique unique unique")
        self.assertEqual(result["components"][0]["points"],20)
        for bad in (None,123,"x"*3001):
            with self.assertRaises(ValueError): evaluate(BY_ID["tb3"],bad)
    def test_non_english(self):
        self.assertIn("Unique identifier",evaluate(BY_ID["tb3"],"యూనిక్ రికార్డు")["matched"])
    def test_valid_gemini_feedback(self):
        q=BY_ID["tb3"];local=evaluate(q,"A record")
        with patch("coach.gemini.generate",return_value={"points":[40,20,10],"strengths":["Relevant"],"improvements":["Clarify"],"tip":"Try an example"}):
            r=ai_feedback(q,q.prompts["en"],"A record",local,"SQL",consent=True)
        self.assertEqual(r["score"],70); self.assertEqual(r["source"],"Gemini")
    def test_invalid_gemini_feedback(self):
        q=BY_ID["tb3"];local=evaluate(q,"A record")
        with patch("coach.gemini.generate",return_value={"points":[999,0,0],"strengths":["a"],"improvements":["b"],"tip":"c"}):
            with self.assertRaises(gemini.GeminiError): ai_feedback(q,q.prompts["en"],"A record",local,"SQL",consent=True)

class ResumeTests(unittest.TestCase):
    def test_synthetic_pdf_real_extraction(self):
        text,truncated=extract_pdf(io.BytesIO(synthetic_pdf(TEXT.splitlines())))
        self.assertIn("Zephyr Orchard Sensor",text)
        self.assertIn("irrigation telemetry parser",text)
        self.assertFalse(truncated)
        questions=local_resume_questions(text,"mixed","advanced",10,"Python","en")
        self.assertEqual(len(questions),10)
        self.assertEqual(len({q.prompts["en"] for q in questions}),10)
        self.assertTrue(any("Zephyr Orchard Sensor" in q.prompts["en"] for q in questions))
        self.assertTrue(any("irrigation telemetry parser" in q.prompts["en"] for q in questions))
        self.assertEqual({q.track for q in questions},{"hr","technical","coding"})
    @unittest.skipUnless(importlib.util.find_spec("fitz") and shutil.which("tesseract"), "Optional local OCR tools unavailable")
    def test_scanned_synthetic_resume_ocr(self):
        import fitz
        with fitz.open(stream=synthetic_pdf(["Zephyr Orchard Sensor","Telemetry parser with Python and SQLite"]),filetype="pdf") as original:
            page=original[0]
            pix=page.get_pixmap(matrix=fitz.Matrix(2,2))
            with fitz.open() as out:
                scanned=out.new_page(width=page.rect.width,height=page.rect.height)
                scanned.insert_image(scanned.rect,stream=pix.tobytes("png"))
                raw=out.tobytes(deflate=True,garbage=4)
        with patch.dict(os.environ,{"RESUME_LOCAL_OCR":"1"}):
            text,_=extract_pdf(io.BytesIO(raw))
        self.assertIn("Zephyr Orchard Sensor",text)
    def test_sparse_resume_distinct(self):
        for track in TRACKS:
            for language in LANGUAGES:
                questions=local_resume_questions("Zephyr Orchard Sensor",track,"beginner",10,"Java",language)
                self.assertEqual(len({q.prompts[language] for q in questions}),10)
    def test_bad_pdf_and_empty(self):
        for data in (b"not a pdf",synthetic_pdf([""])):
            with self.assertRaises(ResumeError):extract_pdf(io.BytesIO(data))
    def test_ai_grounding_and_reject_hallucination(self):
        rows=[{"question":f"Explain design choice {i} for Zephyr Orchard Sensor.","evidence":"Zephyr Orchard Sensor",
               "category":"technical","concepts":["sensor","validation","telemetry"],"tip":"Describe a test."} for i in range(5)]
        with patch("coach.gemini.generate",return_value={"questions":rows}) as call:
            result=ai_resume_questions(TEXT,"technical","beginner",5,"Python","en",consent=True)
            self.assertEqual(len(result),5)
            self.assertIn(TEXT.splitlines()[0],call.call_args.args[0])
            self.assertTrue(call.call_args.kwargs["consent"])
        rows[0]["evidence"]="Invented project not in resume"
        with patch("coach.gemini.generate",return_value={"questions":rows}):
            with self.assertRaises(gemini.GeminiError):ai_resume_questions(TEXT,"technical","beginner",5,"Python","en",consent=True)

class GeminiTransportTests(unittest.TestCase):
    def setUp(self): gemini._calls.clear()
    def test_gate_never_calls(self):
        with patch.dict(os.environ,ENV,clear=True),patch("coach.gemini.request.build_opener") as opener:
            for consent in (False,"true",1,None):
                with self.assertRaises(gemini.GeminiError):gemini.generate("data",consent=consent)
            with patch.dict(os.environ,{"GEMINI_FREE_TIER_CONFIRMATION":""}):
                with self.assertRaises(gemini.GeminiError):gemini.generate("data",consent=True)
            opener.assert_not_called()
    def test_redaction_guard(self):
        for text in ("test@example.invalid", "123456789012"):
            with self.assertRaises(gemini.GeminiError):gemini.check_redacted(text)
        gemini.check_redacted("Synthetic project: telemetry parser")
    def test_fixed_url_and_key_header(self):
        body={"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"{\"ok\": true}"}]}}]}
        response=Mock();response.__enter__=Mock(return_value=response);response.__exit__=Mock(return_value=False)
        response.read.return_value=json.dumps(body).encode()
        with patch.dict(os.environ,ENV,clear=True),patch("coach.gemini.request.build_opener") as opener:
            opener.return_value.open.return_value=response
            self.assertEqual(gemini.generate("redacted test",consent=True),{"ok":True})
            req=opener.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url,gemini.URL)
            self.assertNotIn(ENV["GEMINI_API_KEY"],req.full_url)
            self.assertEqual(req.get_header("X-goog-api-key"),ENV["GEMINI_API_KEY"])
            self.assertNotIn("tools",json.loads(req.data))
    def test_quota_no_retry(self):
        with patch.dict(os.environ,ENV,clear=True),patch("coach.gemini.request.build_opener") as opener:
            opener.return_value.open.side_effect=HTTPError(gemini.URL,429,"quota",{},None)
            with self.assertRaisesRegex(gemini.GeminiError,"429"):gemini.generate("test",consent=True)
            self.assertEqual(opener.return_value.open.call_count,1)
    def test_local_cap(self):
        with patch.dict(os.environ,ENV,clear=True),patch("coach.gemini.request.build_opener") as opener:
            opener.return_value.open.side_effect=HTTPError(gemini.URL,429,"quota",{},None)
            for _ in range(4):
                with self.assertRaises(gemini.GeminiError):gemini.generate("test",consent=True)
            self.assertEqual(opener.return_value.open.call_count,3)
