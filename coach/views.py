import json
from django.core import signing
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST
from .forms import SetupForm, ResumeForm, PDFForm
from .questions import Question, LANGUAGES, LOCALES, LEVELS
from .bank import TRACKS, select_questions
from .feedback import evaluate, MAX_ANSWER
from .resume import extract_pdf, local_resume_questions, ai_resume_questions, ResumeError
from .ai_feedback import ai_feedback
from . import gemini

SALT="coach.question.v2"
TOKEN_AGE=7200

def _status():
    ready, message=gemini.availability()
    return {"gemini_available":ready,"gemini_status":message,"gemini_model":gemini.MODEL}

def _session(request,data,questions,source="Curated local",notice="",is_resume=False):
    language=data["language"]
    public=[]
    for question in questions:
        item=question.public(language)
        payload={"id":question.id,"track":question.track,"level":question.level,
                 "topic":question.topic,"prompt":item["prompt"],"language":language,
                 "concepts":question.concepts,"tip":question.tip,"program":data["program"],
                 "resume":is_resume}
        item.update(token=signing.dumps(payload,salt=SALT,compress=True),category=question.track)
        public.append(item)
    config={"track":TRACKS[data["track"]],"program":data["program"],"level":LEVELS[data["level"]],
            "language":LANGUAGES[language],"locale":LOCALES[language],"language_code":language,
            "questions":public,"question_source":source,"resume_session":is_resume,
            "gemini_available":_status()["gemini_available"]}
    return render(request,"coach/session.html",{"config":config,"notice":notice,**_status()})

@require_GET
def home(request):
    return render(request,"coach/home.html",_status())

@require_http_methods(["GET","POST"])
@never_cache
def practice(request):
    form=SetupForm(request.POST if request.method=="POST" else None)
    if request.method=="POST" and form.is_valid():
        data=form.cleaned_data
        questions=select_questions(data["track"],data["level"],data["count"],data["program"])
        return _session(request,data,questions)
    return render(request,"coach/practice.html",{"form":form,**_status()})

@require_POST
@never_cache
def feedback(request):
    if request.content_type!="application/json":
        return JsonResponse({"error":"Send a JSON object."},status=415)
    try:
        data=json.loads(request.body)
        if not isinstance(data,dict): raise ValueError
        token,answer=data.get("question_token"),data.get("answer")
        if not isinstance(token,str) or len(token)>12000:
            return JsonResponse({"error":"Invalid question. Start a new session."},status=400)
        try:
            info=signing.loads(token,salt=SALT,max_age=TOKEN_AGE)
        except signing.BadSignature:
            return JsonResponse({"error":"Question expired or invalid. Start a new session."},status=400)
        if not isinstance(answer,str) or len(answer)>MAX_ANSWER:
            return JsonResponse({"error":"Answer must be text, at most 3,000 characters."},status=400)
        mode=data.get("mode","local")
        if mode not in ("local","gemini"):
            return JsonResponse({"error":"Invalid feedback mode."},status=400)
        if mode=="gemini" and data.get("consent") is not True:
            return JsonResponse({"error":"Explicit consent required for this answer."},status=400)
        question=Question(info["id"],info["track"],info["level"],info["topic"],
                          {info["language"]:info["prompt"]},tuple((c[0],tuple(c[1])) for c in info["concepts"]),info["tip"])
        local=evaluate(question,answer)
        local.update(source="Local rubric",message="Local heuristic only; keywords and length do not verify correctness. No code executed.")
        # Blank/skipped questions never make outbound calls, even if the browser requests Gemini.
        if mode=="gemini" and answer.strip():
            try:
                return JsonResponse(ai_feedback(question,info["prompt"],answer,local,info["program"],consent=True))
            except gemini.GeminiError as exc:
                local.update(source="Local fallback",message=str(exc)+" Local rubric shown; no automatic retry or upgrade.")
        return JsonResponse(local)
    except (ValueError, UnicodeDecodeError, TypeError, KeyError):
        return JsonResponse({"error":"Invalid request."},status=400)

@require_GET
def dashboard(request):
    return render(request,"coach/dashboard.html")

@require_http_methods(["GET","POST"])
@never_cache
def resume(request):
    pdf_form=PDFForm(); form=ResumeForm(); notice=""
    if request.method=="POST":
        action=request.POST.get("action")
        if action=="extract":
            pdf_form=PDFForm(request.POST,request.FILES)
            if pdf_form.is_valid():
                try:
                    text,truncated=extract_pdf(pdf_form.cleaned_data["pdf"])
                    form=ResumeForm(initial={"resume":text})
                    notice="PDF text extracted locally. Review and redact it below before sending anything."
                    if truncated: notice+=" Text was truncated to 12,000 characters."
                except ResumeError as exc:
                    pdf_form.add_error("pdf",str(exc))
        elif action in ("local","gemini"):
            form=ResumeForm(request.POST)
            if form.is_valid():
                data=form.cleaned_data
                if action=="gemini" and (not data["consent"] or request.POST.get("consent")!="on"):
                    form.add_error("consent","Explicit consent is required before sending this resume text.")
                else:
                    args=(data["resume"],data["track"],data["level"],data["count"],data["program"],data["language"])
                    source="Local resume follow-up"
                    try:
                        if action=="gemini":
                            try:
                                questions=ai_resume_questions(*args,consent=True)
                                source="Gemini · resume-grounded"
                            except gemini.GeminiError as exc:
                                notice=str(exc)+" Local resume follow-ups are shown instead; no retry or upgrade."
                                source="Local fallback · resume follow-up"
                                questions=local_resume_questions(*args)
                        else:
                            questions=local_resume_questions(*args)
                        return _session(request,data,questions,source,notice,is_resume=True)
                    except ResumeError as exc:
                        form.add_error("resume",str(exc))
        else:
            notice="Choose Extract PDF, Local practice, or Generate with Gemini."
    if form.is_bound:
        form.data=form.data.copy()
        form.data.pop("consent",None)
    return render(request,"coach/resume.html",{"form":form,"pdf_form":pdf_form,"notice":notice,**_status()})

@require_GET
def about(request):
    return render(request,"coach/about.html",_status())
