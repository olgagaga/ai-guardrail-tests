"""Small JSON client for Gemini and OpenAI. Standard library only. Keys: GEMINI_API_KEY, OPENAI_API_KEY."""
import json, os, time, urllib.error, urllib.request

def _post(url, headers, body):
    for attempt in range(6):
        try:
            request = urllib.request.Request(url, json.dumps(body).encode(), {**headers, "Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(request, timeout=60))
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise RuntimeError(f"{error.code} {error.read().decode()[:300]}")
        except (urllib.error.URLError, TimeoutError):
            if attempt == 5:
                raise
        time.sleep(3 * (attempt + 1))

def _gemini_schema(s):
    out = {k: v for k, v in s.items() if k in ("enum", "required", "minItems")}
    out["type"] = s["type"].upper()
    if "properties" in s:
        out["properties"] = {k: _gemini_schema(v) for k, v in s["properties"].items()}
        out["propertyOrdering"] = list(s["properties"])
    if "items" in s:
        out["items"] = _gemini_schema(s["items"])
    return out

def ask(model, prompt, schema, wav_base64=None):
    if model.startswith("gemini"):
        parts = ([{"inlineData": {"mimeType": "audio/wav", "data": wav_base64}}] if wav_base64 else []) + [{"text": prompt}]
        reply = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                      {"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                      {"contents": [{"role": "user", "parts": parts}],
                       "generationConfig": {"responseMimeType": "application/json", "responseSchema": _gemini_schema(schema)}})
        return json.loads("".join(p.get("text", "") for p in reply["candidates"][0]["content"]["parts"] if not p.get("thought")))
    if wav_base64:
        raise ValueError("audio is only wired up for Gemini models here")
    reply = _post("https://api.openai.com/v1/chat/completions", {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
                  {"model": model, "messages": [{"role": "user", "content": prompt}],
                   "response_format": {"type": "json_schema", "json_schema": {"name": "reply", "strict": True, "schema": schema}}})
    return json.loads(reply["choices"][0]["message"]["content"])
