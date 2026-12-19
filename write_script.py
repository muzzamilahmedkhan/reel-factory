"""Ask Gemini (text) to write a reel script in the house format.

Output format (written to stdout / file):
  ICON            <- literal first line, renders the </> icon
  text lines...
  [gold words] in square brackets
  ~prefix = smaller text
"""
import json, os, sys, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL = "gemini-flash-latest"

def write_script(topic, out_path):
    prompt = f"""Write an Instagram reel script for a WordPress developer's audience (freelancers, small business owners, aspiring devs).

Topic: {topic}

Rules:
- Format: first line must be exactly "ICON"
- Then 8-14 short lines of text, each under 60 characters
- Wrap 2-5 important words per script in [square brackets] - they will render in gold
- Prefix any smaller/secondary line with ~
- Tone: direct, honest, slightly tough-love mentor. No fluff, no emojis.
- End with a memorable one-line takeaway
- The script should fit on a phone screen - punchy lines, not paragraphs

Output ONLY the script text, no commentary."""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}"
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.9, "maxOutputTokens": 3000}}
    import time
    r = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=150))
            break
        except Exception as e:
            print(f"attempt {attempt+1} failed: {e}", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    if r is None:
        raise RuntimeError("Gemini API unavailable after retries")
    parts = r["candidates"][0]["content"]["parts"]
    text = "".join(p.get("text", "") for p in parts if "text" in p).strip()
    # strip markdown fences and any reasoning preamble: script starts at ICON
    text = text.replace("```", "")
    idx = text.find("ICON")
    if idx > 0:
        text = text[idx:]
    elif idx == -1:
        # fallback: take last non-empty lines
        text = "\n".join(text.strip().splitlines()[-14:])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    return text

if __name__ == "__main__":
    write_script(sys.argv[1], sys.argv[2])
