"""Runs the 3 prompt styles on all 30 tickets with Gemini Flash and fills styles_eval.csv.
Setup:  pip install google-genai pandas
        export GEMINI_API_KEY=...        (free key from aistudio.google.com)
Run:    python run_eval.py
"""
import os, re, time, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from google import genai

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
CATS = ["Refund","Shipping","Login","Payment","Account","Product Quality","Order Change","Other"]
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
styles = {"zero_shot":"prompts/zero_shot.txt","few_shot":"prompts/few_shot.txt","role_based":"prompts/role_based.txt"}
prompts = {k: open(v, encoding="utf-8").read() for k, v in styles.items()}

def normalize(text):
    t = (text or "").strip().strip(".").lower()
    for c in CATS:
        if t == c.lower(): return c
    for c in CATS:                       # fallback: category mentioned in output
        if c.lower() in t: return c
    return "INVALID"

def classify(template, ticket):
    for attempt in range(8):
        try:
            r = client.models.generate_content(
                model=MODEL, contents=template.replace("{ticket_text}", ticket),
                config={"temperature": 0})
            return normalize(r.text)
        except Exception as e:
            m = re.search(r"retry in ([\d.]+)s", str(e))   # honour the server's wait time
            wait = float(m.group(1)) + 1 if m else 3 * (attempt + 1)
            print(f"retry in {wait:.0f}s:", str(e)[:60]); time.sleep(wait)
    return "ERROR"

df = pd.read_csv("styles_eval.csv", dtype=str).fillna("")
for k in styles:
    col = f"{k}_pred"
    todo = [i for i in df.index if df.at[i, col] in ("", "ERROR", "INVALID")]   # resume: only redo missing rows
    with ThreadPoolExecutor(4) as ex:   # parallel calls for speed
        for i, pred in zip(todo, ex.map(lambda i: classify(prompts[k], df.at[i, "ticket_text"]), todo)):
            df.at[i, col] = pred
    df[f"{k.split('_')[0] if k!='role_based' else 'role'}_correct"] = df[f"{k}_pred"] == df.ground_truth
df.to_csv("styles_eval.csv", index=False)

print(f"\nModel: {MODEL}")
for name, col in [("Zero-shot","zero_correct"),("Few-shot","few_correct"),("Role-based","role_correct")]:
    print(f"{name:11s} {df[col].sum()}/30 = {df[col].mean():.1%}")
print("\nTickets where styles disagree:")
cols = ["ticket_id","ground_truth","zero_shot_pred","few_shot_pred","role_based_pred"]
print(df[(df.zero_correct!=df.few_correct)|(df.few_correct!=df.role_correct)][cols].to_string(index=False))
print("\nTickets every style got wrong:")
print(df[~(df.zero_correct|df.few_correct|df.role_correct)][cols+["ticket_text"]].to_string(index=False))
