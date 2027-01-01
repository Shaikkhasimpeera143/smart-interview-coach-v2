from django import forms
from .questions import LEVELS, LANGUAGES
from .bank import TRACKS, PROGRAMMING, COUNTS
from .resume import MAX_TEXT

class SetupForm(forms.Form):
    track = forms.ChoiceField(choices=TRACKS.items(), initial="technical", label="Interview type")
    program = forms.ChoiceField(choices=PROGRAMMING.items(), initial="Python", label="Programming language")
    language = forms.ChoiceField(choices=LANGUAGES.items(), initial="en", label="Question / voice language")
    level = forms.ChoiceField(choices=LEVELS.items(), initial="beginner", label="Difficulty")
    count = forms.TypedChoiceField(choices=[(n, f"{n} questions") for n in COUNTS], coerce=int, initial=5, label="Question count")

class PDFForm(forms.Form):
    pdf = forms.FileField(label="Resume PDF", widget=forms.ClearableFileInput(attrs={"accept":".pdf,application/pdf"}))

class ResumeForm(SetupForm):
    resume = forms.CharField(label="Review or paste extracted text", max_length=MAX_TEXT,
        widget=forms.Textarea(attrs={"rows":12,"placeholder":"Paste redacted skills, projects and experience here…","autocomplete":"off","spellcheck":"false"}))
    consent = forms.BooleanField(required=False, label="I have permission to share this redacted resume text and consent to sending it to Google Gemini Free Tier. It contains no personal, sensitive or confidential information.")
