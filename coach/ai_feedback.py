"""Validated model feedback with a transparent score breakdown."""
import json
from . import gemini

RUBRIC=(("Correctness / relevance",50),("Reasoning and completeness",30),("Clarity and examples",20))

def ai_feedback(question, prompt, answer, local, program, *, consent):
    gemini.check_redacted(prompt+"\n"+answer)
    request=("Evaluate a practice answer, NOT a hiring decision. Be specific, assess correctness and relevance, "
             "reasoning/completeness and clarity/examples; no code execution and do not claim code was tested. "
             "Return JSON with integer points in the ranges [0,50], [0,30], [0,20] respectively under "
             "points (array of 3 integers), strengths (array of 1-4 short strings), improvements "
             "(array of 1-4 short strings), and tip (short string). Do not repeat personal information. "
             "Input data: "+json.dumps({"question":prompt,"track":question.track,"level":question.level,
                                          "programming_language":program,"answer":answer},ensure_ascii=False))
    obj=gemini.generate(request,consent=consent)
    points=obj.get("points"); strengths=obj.get("strengths"); improvements=obj.get("improvements"); tip=obj.get("tip")
    def valid_list(v):
        return isinstance(v,list) and 1<=len(v)<=4 and all(isinstance(s,str) and 1<=len(s.strip())<=300 for s in v)
    if not (isinstance(points,list) and len(points)==3 and
            all(type(n) is int and 0<=n<=maxp for n,(_,maxp) in zip(points,RUBRIC)) and
            valid_list(strengths) and valid_list(improvements) and isinstance(tip,str) and 1<=len(tip.strip())<=400):
        raise gemini.GeminiError("Gemini feedback failed validation. Local rubric used.")
    data=dict(local)
    data.update(score=sum(points),components=[{"label":label,"points":n,"max":maximum} for n,(label,maximum) in zip(points,RUBRIC)],
                matched=strengths,missing=improvements,suggestions=improvements,tip=tip,
                source="Gemini",message="Gemini assessment; model judgments can be wrong. No code was executed.")
    return data
