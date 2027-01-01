# Smart Interview Coach v2

A runnable, responsive dark-navy Django interview-practice mini-project for adult students and reviewers. Choose HR, Technical, Coding or Mixed; practice curated questions or questions grounded in any supported uploaded PDF resume. Optional Gemini provides generated resume questions and answer feedback, with local fallback. Neither local nor model feedback is a hiring decision, skill verification, or code execution.

## Quick start (local, no AI key needed)

Python 3.10+ (3.12 recommended). Extract the ZIP, open the folder containing `manage.py` in VS Code, then manually create an environment and install dependencies.

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

Open http://127.0.0.1:8000/. Stop the server with Ctrl+C. If Windows activation is blocked, activate with Command Prompt using `.venv\Scripts\activate.bat`, or use `.venv\Scripts\python.exe` directly.

Django 5.2.x and pypdf 6.x are the only required third-party packages; installation is manual. For offline installation, provide appropriate dependency wheels and run `python -m pip install --no-index --find-links wheelhouse -r requirements.txt` yourself. No installers, automatic package installation, keys, API credentials, migrations, accounts or external services are required for local operation. No database models are used.

## Optional Gemini: strictly free-tier configuration

### Model and limits (checked 2027-01-01)

The app pins the **standard text generation** model `gemini-3.1-flash-lite`. Google's [official pricing](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite) lists free input and output on the Free Tier for this model. The [official model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) lists supported text input/output and a 1,048,576-token input / 65,536-token output context limit; this app uses far smaller limits. The provider may change model availability, limits or pricing.

- Review the project's current [active rate limits](https://aistudio.google.com/rate-limit?timeRange=last-28-days) in AI Studio. Google applies RPM (requests/minute), TPM (input tokens/minute), and RPD (requests/day) per project, not per key; exact active limits vary by account/model and are not guaranteed. Daily request quotas reset at midnight Pacific time. See [official rate-limit documentation](https://aistudio.google.com/docs/rate-limits).
- The demo imposes a conservative additional in-memory cap: **3 outbound requests per rolling minute and 20 per rolling 24 hours per server process** (restarts reset these caps; provider quotas remain authoritative). It limits resume text to 12,000 characters, answers to 3,000, prompt size to 24,000 characters, model output to 4,096 tokens for resume questions / 2,048 for feedback, response bytes to 256 KiB, and HTTP timeout to 25 seconds. Each requested resume generation or answer feedback consumes one request; skipped/local questions consume none.
- No billing API, paid endpoints, search grounding, tools, caching requests, code execution, automatic retries, model switching, or automatic upgrades exist. On quota exhaustion (429), missing credentials, model unavailability, blocked/invalid responses or a timeout, the UI clearly identifies **Local fallback**, with a safe error message. Use local practice or wait for quota reset and manually start a new consented request.
- **Use only a dedicated non-billing Google Cloud project**. An API key by itself cannot prove the project's billing state; the operator must verify the key's project has **Free Tier and no linked billing account**. The app requires an explicit environment confirmation before it will make a request; this is not an independent billing audit. Never attach billing, credits, or a payment method to that project. Disable Gemini immediately if free availability changes, billing is linked or you cannot confirm the status.

### Configuration steps

1. In [Google AI Studio](https://aistudio.google.com/projects), use a dedicated project. Verify its Free Tier status and verify that billing is not linked in Google Cloud Console. Do not click Set up billing, prepay, subscribe, or upgrade. Read [billing documentation](https://aistudio.google.com/docs/billing).
2. Verify the model is still eligible for free standard text generation and check current quota at the links above. Create an API key for the confirmed non-billing project in [AI Studio API keys](https://aistudio.google.com/api-keys). Restrict the key to the Generative Language API where available.
3. Set these process-local environment variables in the terminal running Django. Substitute your own key privately. **Never paste a real key into the source, browser JavaScript, resume, Git repository, or chat.** Do not commit shell history containing secrets. The app does not load a .env file automatically.

Windows PowerShell:

```powershell
$env:GEMINI_ENABLED = "1"
$env:GEMINI_FREE_TIER_CONFIRMATION = "I_CONFIRMED_NO_BILLING"
$env:GEMINI_API_KEY = "<your private key>"
python manage.py runserver
```

macOS/Linux (read without echo when possible):

```bash
export GEMINI_ENABLED=1
export GEMINI_FREE_TIER_CONFIRMATION=I_CONFIRMED_NO_BILLING
read -rs -p "Gemini API key: " GEMINI_API_KEY; echo
export GEMINI_API_KEY
python manage.py runserver
```

The examples are instructions only; no key is included. The app uses Python's standard-library HTTPS client with a fixed endpoint and key header server-side. The browser never receives the key. No redirect or proxy forwarding. Disable by removing `GEMINI_ENABLED` or setting it to 0; restart Django. The feature is disabled by default, and setup is not needed for local mode.

### Consent and provider data use (important)

Review [Gemini API Additional Terms](https://aistudio.google.com/docs/terms#data-use-unpaid) and the [Google privacy policy](https://policies.google.com/privacy). Under unpaid/free-tier terms, Google may use prompts and generated responses to provide and improve its products, services and ML technology; human reviewers may see/process submissions. **Do not send personal, sensitive or confidential information to unpaid services.** This app is for adult reviewers/students (18+), for professional/educational practice in supported regions; the cited terms restrict free API client availability in the EEA, Switzerland, and UK. Verify your eligibility before enabling.

- PDF files are parsed locally; no PDF bytes are sent to Google. Review the extracted text and manually remove names, emails, phone numbers, addresses, IDs, private portfolio links, employer/client secrets, and any other identifying/sensitive/confidential content. Only submit a redacted resume with permission. You may paste text instead.
- On Resume, check the request-specific consent checkbox and explicitly choose **Generate with Gemini**. Local practice does not send anything even if the box is checked. Consent is unchecked after editing, loading or navigating back.
- For each answer, check a separate checkbox and click **Gemini feedback**. Only the current question (including any quoted redacted resume evidence), selected mode/level/programming language and answer are sent. Consent resets when the answer changes or the question finishes. Skipping never sends an answer to Gemini. Local feedback always remains usable.
- Server-side checks require explicit consent, the enable flag, no-billing confirmation and a private key. Obvious email addresses and long unbroken contact/ID numbers are blocked before transmission, but this is **not complete PII detection**. Redaction remains the user's responsibility.
- The software does not retain raw PDFs, raw answers or full resume text in a database. Accepted PDFs are generally handled in memory within the size limit; Django may temporarily spool oversized uploads and closes upload files at request end. Resume preview is displayed locally, then sent into the session as question-level excerpts only. Expiring signed question data is visible to the browser, not encrypted. The raw answer and resume are not written into localStorage. No external analytics, CDNs, external fonts or automatic third-party requests. Explicit links open the provider documentation only when clicked.

## Using the project

### Practice
Choose one of **HR, Technical, Coding, Mixed**, programming language **Python, Java, C, C++, JavaScript, SQL**, **Beginner, Intermediate, Advanced**, and **5 or 10** questions. Technical sets combine selected-language topics with foundational CSE questions; coding sets include selected-language algorithm or SQL exercises. HR questions are independent of the programming language. Mixed rotates HR, technical and coding. The spoken/question language is a separate English/Telugu/Hindi setting; some SQL exercise statements remain English, as do scoring rubrics. The UI is English.

Question selection is deterministic. Each mode/level/language combination can supply 10 distinct questions (Mixed interleaves sets). The coding editor accepts plain text or pseudocode, does not compile or execute it. Dictation is optional and only works with browser Web Speech on-device recognition (`processLocally` and `available()`) and an existing language pack; no audio file is saved and no cloud speech fallback is used. Type if unavailable.

### Resume
1. Upload a **text-bearing PDF** (5 MB, 1–20 pages) and select **Extract text**. There is no fixed resume or required skill list. Extracted text is displayed in a review box, truncated to 12,000 characters if needed. A malformed or encrypted PDF produces a clear error; use an unlocked copy or paste text.
2. For **image-only scanned pages**, optional local OCR is available. Install the supplemental requirements manually and install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) with English language data on your OS. This is optional and offline at runtime. Check `tesseract --list-langs` for `eng`, then enable:

   Windows: `$env:RESUME_LOCAL_OCR = "1"`

   macOS/Linux: `export RESUME_LOCAL_OCR=1`

   Manual Python install: `python -m pip install -r requirements-ocr.txt`

   Restart Django. PyMuPDF renders only pages without extractable text; local Tesseract processes bounded grayscale images through stdin/stdout, with 15-second timeout per page. English OCR only, results can be wrong; review/edit the text. No OCR plugins, model files or executable are automatically installed. If OCR fails or a scan is not legible, paste a locally extracted text version.
3. Select the session settings. **Local practice** creates dynamic follow-ups using actual resume lines; if there are few lines, it asks distinct follow-up variations. **Generate with Gemini** creates exactly 5 or 10 model-generated, resume-specific questions using the redacted text. Each item includes a short exact evidence quote and category; the server checks the count, distinctness, quote presence, lengths, and mode. Invalid output triggers explicit local fallback. Exact evidence checks reduce hallucination risk but do not prove that generated claims/questions are accurate.
4. Answer in the interview screen, choose feedback for each answer, and finish to see results. Do not use these scores to screen or rank real applicants.

### Feedback and results
- **Local rubric**: concept coverage (60), length (25; targets 25/40/55 words), explanation/example marker (15), each component rounded independently. Three alias groups per question, each credited once. For coding, rubric terms are textual signals, not test results; generic resume follow-ups use broadly applicable concepts. Meaningful paraphrases may miss and keyword stuffing may score well.
- **Gemini**: validated integer points for correctness/relevance (0–50), reasoning/completeness (0–30), clarity/examples (0–20); score is the sum. Strengths, improvements and study tip come from the model. Invalid/out-of-bounds model output triggers the local rubric labeled Local fallback. Model feedback can be incorrect; code is never executed and actual correctness is not guaranteed.
- Blank/skipped answers score zero. The session score is the rounded mean including skips. Local and Gemini scores are **not comparable assessments**, though mixed sessions calculate the arithmetic average for practice. Dashboard shows each question's scoring source, completed sessions, best and average session score, and count answered. History is up to 50 completed sessions per browser origin under `smart-interview-coach-history-v2`; old v1 history is not migrated. The locally saved history includes date, setup, source and scores, not resume text, resume-derived prompts, raw answers, or Gemini feedback text. Clear history from Dashboard; clear old v1 entries through your browser's site-data settings. Unfinished sessions do not persist. A session question token expires after two hours or server restart with a new development key.

## Layout

```text
smart_interview_coach_v2/
├── manage.py
├── requirements.txt
├── requirements-ocr.txt
├── README.md
├── interview_coach/        # Django settings and URL configuration, WSGI, ASGI
├── coach/
│   ├── questions.py        # original localized question definitions
│   ├── bank.py             # expanded modes, programming languages, question selection
│   ├── feedback.py         # local evaluator
│   ├── resume.py           # PDF extraction, optional OCR, resume-grounded prompts
│   ├── gemini.py           # pinned, consent-gated server-side REST transport
│   ├── ai_feedback.py      # validated model score and response
│   ├── forms.py, views.py, urls.py
│   ├── templates/coach/    # five navigation pages and interview session
│   ├── static/coach/       # responsive CSS and JS
│   └── tests/             # Python logic, synthetic PDFs, mocked AI, Django integration
└── tests/                 # dependency-free Node tests of browser logic
```

## Test and verify

After installing requirements manually:

```bash
python manage.py check
python manage.py test
```

Logic tests with already installed pypdf (Django not needed):
```bash
python -m unittest coach.tests.test_rules -v
```

Optional Node.js 18+ tests, no npm installs:
```bash
node --test tests/*.test.js
```

The integration and transport tests mock Gemini; they do not need an API key and never contact Google. Synthetic PDF content is fictional, generated by the test code (no private resume). Optional OCR test skips if PyMuPDF/Tesseract support is not present; install English data manually to run it.

Manual smoke test:
1. Open all pages, including mobile-width menu. Choose each interview type and several programming languages; verify 5/10 distinct questions.
2. Answer locally, skip, finish, and confirm results plus persistent Dashboard history. Clear history and refresh.
3. Upload a newly created synthetic PDF with unique project name, extract and review it. Start a local resume session and verify the name is quoted. Try a malformed/oversized/scan PDF and observe the error or enabled OCR.
4. With an eligible non-billing project manually configured, consent separately to an explicitly redacted **synthetic** resume and answer, then verify Gemini sources/score breakdown. Deny consent and confirm local mode only. On quota/network/invalid model response, verify the labeled local fallback. Do not send real personal data just to test.
5. Check on-device speech only with supported browser/lang pack; otherwise verify typing fallback.

**Verification for this ZIP:** Python logic/synthetic-resume tests (including actual text extraction and locally available OCR, plus mocked Gemini request/validation/limit tests), Node session/history tests and source syntax checks were run. Django was not installed in the build environment; the full Django integration suite and browser end-to-end test must be run after manual setup. No real Gemini request was made, no package was installed, and no private data or live key was used.

## Deployment boundary

Local educational demo only; not hardened for public hosting. Django's development server binds to loopback by default. Do not publicly expose it or use DEBUG settings for production. A disposable random key is created on startup unless you set `DJANGO_SECRET_KEY` in your own environment. The app uses CSRF tokens, signed expiring questions, server-side input bounds and response checks. If you deploy, separate authentication, access controls, upload isolation/resource limits, secure configuration and privacy review are required.
