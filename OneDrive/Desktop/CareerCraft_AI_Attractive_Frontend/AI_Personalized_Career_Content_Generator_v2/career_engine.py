import json
import re
import requests

SYSTEM_PROMPT = """
Act as an evidence-aware university career coach. Use only facts supplied in the student profile.
Never invent grades, certificates, employers, internships, achievements, metrics or skills.
Clearly distinguish current skills from recommended skills. Never claim a skill-gap item is already mastered.
Keep all sections consistent with the same profile and target role.
Return valid JSON only with exactly these fields:
{
 "professional_summary": "70-110 word professional summary; do not invent facts.",
 "skill_gaps": [{"skill":"...", "priority":"High|Medium|Low", "why_it_matters":"...", "evidence":"Practical project/task to demonstrate it."}],
 "learning_roadmap": [{"stage":"...", "duration":"...", "focus":"...", "resources":"Resource types or known learning platforms; do not invent URLs."}],
 "interview_questions": [{"question":"...", "answer_guidance":"...", "practice_tip":"..."}],
 "resume_content":"Plain-text resume content with headline, summary, Current skills, Skills to develop, projects and career objective. Never list skills to develop as existing skills."
}
Give 4-7 skill gaps, 3-5 roadmap stages and 6 interview questions. Make recommendations realistic for the experience level.
"""

def extract_json(raw):
    raw = (raw or "").strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.I)
    raw = re.sub(r"\s*```$", "", raw)
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("The AI did not return valid JSON. Try again or use a different model.")
    return json.loads(raw[start:end+1])

class CareerEngine:
    def __init__(self, provider, api_key="", model="", ollama_url=""):
        self.provider = provider
        self.api_key = api_key.strip()
        self.model = model.strip()
        self.ollama_url = ollama_url.strip().rstrip("/")

    def generate(self, profile):
        prompt = SYSTEM_PROMPT + "\n\nSTUDENT PROFILE:\n" + json.dumps(profile, ensure_ascii=False)
        if self.provider.startswith("Ollama"):
            if not self.model:
                raise ValueError("Enter an Ollama model name, such as llama3.2.")
            try:
                response = requests.post(
                    self.ollama_url + "/api/chat",
                    json={"model":self.model,"messages":[{"role":"user","content":prompt}],
                          "stream":False,"format":"json","options":{"temperature":0.3}},
                    timeout=240
                )
                response.raise_for_status()
                raw = response.json().get("message",{}).get("content","")
            except requests.exceptions.ConnectionError:
                raise RuntimeError("Cannot connect to Ollama. Open Ollama, then check http://localhost:11434. Follow SETUP.md.")
            except requests.exceptions.Timeout:
                raise RuntimeError("Ollama took too long. Try a smaller model such as llama3.2:1b.")
            except requests.exceptions.HTTPError as e:
                detail = response.text[:500] if response is not None else str(e)
                raise RuntimeError(f"Ollama error: {detail}. Confirm the model is downloaded using `ollama pull {self.model}`.")
        else:
            if not self.api_key:
                raise ValueError("Paste your Gemini API key in the sidebar.")
            try:
                response = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
                    params={"key":self.api_key},
                    json={"contents":[{"parts":[{"text":prompt}]}],
                          "generationConfig":{"responseMimeType":"application/json","temperature":0.3}},
                    timeout=120
                )
                if response.status_code == 400 or response.status_code == 403:
                    raise RuntimeError(f"Gemini rejected the request ({response.status_code}): {response.text[:500]}")
                if response.status_code == 429:
                    raise RuntimeError("Gemini quota/rate limit reached (429). Try later or switch to Ollama local mode.")
                response.raise_for_status()
                candidates = response.json().get("candidates",[])
                raw = candidates[0]["content"]["parts"][0]["text"] if candidates else ""
            except requests.exceptions.RequestException as e:
                raise RuntimeError(f"Could not reach Gemini: {e}")
        try:
            data = extract_json(raw)
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            raise ValueError(f"Could not parse AI response: {e}")
        required = ["professional_summary","skill_gaps","learning_roadmap","interview_questions","resume_content"]
        missing = [k for k in required if k not in data]
        if missing:
            raise ValueError("AI response is missing: " + ", ".join(missing) + ". Try generating again.")
        return data
