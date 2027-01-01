"""Extract PDF text locally and construct resume-grounded practice questions."""
import io
import os
import shutil
import subprocess
import json
import re
from .questions import Question
from . import gemini
from .bank import TRACKS, PROGRAMMING
from .questions import LEVELS, LANGUAGES

MAX_PDF = 5 * 1024 * 1024
MAX_PAGES = 20
MAX_TEXT = 12000

class ResumeError(ValueError):
    pass

def _ocr_page(raw, index):
    """Optional local-only OCR. No shell, external APIs, or automatic installs."""
    if os.environ.get("RESUME_LOCAL_OCR") != "1":
        return ""
    try:
        import fitz
        executable = shutil.which("tesseract")
        if not executable:
            raise ResumeError("OCR is enabled but Tesseract is not installed. Install it manually or paste text.")
        with fitz.open(stream=raw, filetype="pdf") as doc:
            page=doc[index]
            rect=page.rect
            # Bound render dimensions and image data. No external resource loading.
            zoom=min(2.5,1600/max(rect.width,1),2200/max(rect.height,1))
            pix=page.get_pixmap(matrix=fitz.Matrix(zoom,zoom),colorspace=fitz.csGRAY,alpha=False)
            image=pix.tobytes("png")
        proc=subprocess.run([executable,"stdin","stdout","-l","eng"],input=image,
                            stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=15,check=True)
        return proc.stdout.decode("utf-8",errors="replace")[:MAX_TEXT]
    except ResumeError:
        raise
    except (ImportError,OSError,subprocess.SubprocessError,RuntimeError,ValueError):
        raise ResumeError("Local OCR failed. Verify PyMuPDF, Tesseract and its English language data, or paste text.") from None

def extract_pdf(file):
    """Read a text-bearing PDF. No cloud upload or OCR."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ResumeError("PDF extraction requires pypdf. Install requirements manually.") from None
    try:
        if getattr(file,"size",0)>MAX_PDF:
            raise ResumeError("PDF must be at most 5 MB.")
        raw=file.read(MAX_PDF+1)
        if len(raw)>MAX_PDF:
            raise ResumeError("PDF must be at most 5 MB.")
        if not raw.startswith(b"%PDF-"):
            raise ResumeError("Choose a valid PDF file.")
        reader=PdfReader(io.BytesIO(raw),strict=False)
        if reader.is_encrypted:
            raise ResumeError("Password-protected PDFs are not supported. Use an unlocked copy.")
        if not 1 <= len(reader.pages) <= MAX_PAGES:
            raise ResumeError("PDF must contain 1 to 20 pages.")
        chunks=[]
        remaining=MAX_TEXT+1
        for index,page in enumerate(reader.pages):
            # Avoid processing oversized decoded streams in this small local demo.
            contents=page.get_contents()
            if contents is not None and len(contents.get_data())>10*1024*1024:
                raise ResumeError("PDF page content is too large. Use a simpler PDF or paste text.")
            text=(page.extract_text() or "").replace("\x00","")
            if not any(ch.isalnum() for ch in text):
                text=_ocr_page(raw,index)
            chunks.append(text[:remaining])
            remaining-=len(chunks[-1])
            if remaining<=0: break
        text="\n".join(chunks).strip()
        if not text or not any(ch.isalnum() for ch in text):
            raise ResumeError("No extractable text found. For scanned PDFs, enable optional local OCR (see README) or paste text.")
        return text[:MAX_TEXT], len(text)>MAX_TEXT
    except ResumeError:
        raise
    except Exception:
        raise ResumeError("Could not extract text from this PDF. Try another PDF or paste the text.") from None

def compact(text):
    return " ".join(text.split())

def evidence_lines(text):
    """Extract readable, resume-specific excerpts rather than matching fixed skills."""
    found=[]
    for line in text.splitlines():
        line=compact(line).strip("•-–| ")
        if not line or len(line)<8 or "@" in line or re.search(r"\b(?:https?://|www\.)|\+?\d[\d ()-]{8,}\d",line,re.I):
            continue
        if line.casefold() in ("education","skills","experience","projects","summary","certifications"): continue
        if len(line)>140:
            line=line[:140].rsplit(" ",1)[0] or line[:140]
        if line not in found: found.append(line)
    if not found:
        raise ResumeError("Add at least one meaningful project, skill or experience line (without contact details).")
    return found[:40]

# Variations are templates, but their substance comes from exact resume excerpts.
LOCAL_TEMPLATES={
"hr":[("Describe your own contribution to this resume item.", "ఈ resume అంశంలో మీ పాత్రను వివరించండి.", "इस resume विवरण में अपना योगदान बताएं।"),
      ("What challenge did you face here, and how did you respond?", "ఇందులో ఎదురైన సమస్యను ఎలా పరిష్కరించారు?", "इसमें आई चुनौती और अपनी प्रतिक्रिया बताएं।"),
      ("What did you learn, and how would you improve your approach?", "ఏం నేర్చుకున్నారు? పద్ధతిని ఎలా మెరుగుపరుస్తారు?", "आपने क्या सीखा और अपना तरीका कैसे सुधारेंगे?")],
"technical":[("Explain the technical approach behind this item, including an example.", "ఈ అంశం వెనుక technical approach ను ఉదాహరణతో చెప్పండి.", "इस विवरण का technical तरीका उदाहरण सहित समझाएं।"),
             ("How would you verify that the implementation works?", "implementation సరిగ్గా పనిచేస్తుందో ఎలా పరీక్షిస్తారు?", "implementation सही है या नहीं कैसे जांचेंगे?"),
             ("Discuss a design trade-off or limitation in this area.", "ఈ అంశంలోని design trade-off లేదా పరిమితి చెప్పండి.", "इस क्षेत्र का design trade-off या सीमा बताएं।")],
"coding":[("Propose a small coding task related to this item and outline your solution.", "ఈ అంశానికి సంబంధించిన coding task, solution వివరించండి.", "इस विवरण से जुड़ा coding task और समाधान बताएं।"),
          ("Write pseudocode or code to validate a relevant input.", "సంబంధిత input validation కోసం code లేదా pseudocode రాయండి.", "संबंधित input validation का code या pseudocode लिखें।"),
          ("Describe suitable edge cases and how your code handles them.", "edge cases, code వాటిని ఎలా handle చేస్తుందో చెప్పండి.", "edge cases और code उन्हें कैसे संभालेगा बताएं।")]}
VARIATIONS=[
("Explain the assumptions.", "assumptions వివరించండి.", "assumptions बताएं।"),
("Give one concrete example.", "ఒక నిర్దిష్ట ఉదాహరణ ఇవ్వండి.", "एक ठोस उदाहरण दें।"),
("Explain what you would do differently.", "మీరు ఏం మార్చుతారో చెప్పండి.", "आप क्या अलग करेंगे बताएं।"),
("Explain how you would measure the outcome.", "ఫలితాన్ని ఎలా కొలుస్తారో చెప్పండి.", "परिणाम कैसे मापेंगे बताएं।")]
def local_resume_questions(text, track, level, count, program, language):
    lines=evidence_lines(text)
    questions=[]
    for i in range(count):
        category = ("hr","technical","coding")[i%3] if track=="mixed" else track
        excerpt=lines[i%len(lines)]
        variants=LOCAL_TEMPLATES[category]
        variant_index=(i//max(1,len(lines)))%len(variants)
        template=variants[variant_index][list(LANGUAGES).index(language)]
        extra=VARIATIONS[(i//max(1,len(lines)*len(variants)))%len(VARIATIONS)][list(LANGUAGES).index(language)]
        # If snippets are scarce, multiple distinct follow-up questions intentionally reuse them.
        prompt=f'{template} {extra} — "{excerpt}"'
        if category!="hr": prompt+=f" ({program})"
        level_note={"en":{"beginner":"Use a simple example.","intermediate":"Discuss alternatives and testing.","advanced":"Discuss risks, constraints and trade-offs."},
                    "te":{"beginner":"సులభమైన ఉదాహరణ ఇవ్వండి.","intermediate":"alternatives, testing చెప్పండి.","advanced":"risks, constraints, trade-offs చెప్పండి."},
                    "hi":{"beginner":"सरल उदाहरण दें।","intermediate":"alternatives और testing बताएं।","advanced":"risks, constraints और trade-offs बताएं।"}}[language][level]
        prompt+=" "+level_note
        concepts=(("Specific approach",("approach","method","built","used","implemented","code","query")),
                  ("Reason or example",("because","example","for example","reason","ఉదాహరణ","उदाहरण")),
                  ("Outcome or testing",("result","test","outcome","improved","edge case","फीडबैक","ఫలితం")))
        questions.append(Question(f"resume{i}",category,level,"Resume follow-up",{language:prompt},
                                  concepts,"Discuss the claim honestly, your own contribution, and evidence or tests."))
    # Prompt uniqueness is enforced even with short resumes and mixed categories.
    return questions

def _short_string(value, limit, min_len=1):
    return isinstance(value,str) and min_len<=len(value.strip())<=limit

def ai_resume_questions(text, track, level, count, program, language, *, consent):
    gemini.check_redacted(text)
    prompt=("Generate exactly "+str(count)+" interview questions grounded only in this redacted resume. "
            "Mode: "+TRACKS[track]+". Difficulty: "+LEVELS[level]+". Programming language: "+program+
            ". Output question language: "+LANGUAGES[language]+". For Mixed rotate HR, Technical and Coding. For a single mode, set every category to that mode in lowercase: hr, technical, or coding. Technical questions must ask for discussion, not code. "
            "Questions must be distinct and address real projects, skills or experience in the resume; "
            "avoid inventing claims, identifying details, demographic or protected traits. Each question must "
            "include a SHORT exact evidence quote from the resume (8-140 characters, no personal details). "
            "For coding, ask for code/pseudocode relevant to a resume claim (no execution). "
            "Return JSON exactly like {\"questions\":[{\"question\":\"...\",\"evidence\":\"exact quote\","
            "\"category\":\"hr|technical|coding\",\"concepts\":[\"short keyword\",\"short keyword\",\"short keyword\"],"
            "\"tip\":\"brief study tip\"}]}. Resume data: "+json.dumps(text,ensure_ascii=False))
    doc=gemini.generate(prompt,consent=consent,max_output_tokens=4096)
    rows=doc.get("questions")
    if not isinstance(rows,list) or len(rows)!=count:
        raise gemini.GeminiError("Gemini did not return the requested number of grounded questions.")
    result=[]; seen=set(); categories=set()
    for i,row in enumerate(rows):
        if not isinstance(row,dict):
            raise gemini.GeminiError("Gemini question format was invalid.")
        question,evidence,cat,concepts,tip=(row.get(k) for k in ("question","evidence","category","concepts","tip"))
        if not (_short_string(question,600,12) and _short_string(evidence,140,8) and
                compact(evidence) in compact(text) and isinstance(cat,str) and cat in ("hr","technical","coding") and
                (track=="mixed" or cat==track or (track=="technical" and cat=="coding")) and isinstance(concepts,list) and len(concepts)==3 and
                all(_short_string(c,80) for c in concepts) and _short_string(tip,240)):
            raise gemini.GeminiError("Gemini output could not be validated against the resume. Local fallback used.")
        key=compact(question).casefold()
        if key in seen: raise gemini.GeminiError("Gemini returned repeated questions.")
        seen.add(key); categories.add(cat)
        # Show the quoted evidence alongside the model question, so grounding is inspectable.
        result.append(Question(f"resume{i}",cat,level,"Resume follow-up",{language:f'{question.strip()} — "{evidence.strip()}"'},
                               tuple((c.strip(),(c.strip(),)) for c in concepts),tip.strip()))
    if track=="mixed" and len(categories)!=3:
        raise gemini.GeminiError("Gemini did not cover all three interview types.")
    return result
