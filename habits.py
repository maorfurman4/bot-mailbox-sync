"""📈 מה מאור פותח ומה לא (17.12): פעם ביום סורקים 30 יום אחורה — לכל שולח כמה מיילים וכמה נפתחו.
הממיין החכם מקבל את זה ליד כל מייל ("תמיד נפתח" / "אף פעם לא נפתח"), וב-1 לחודש יוצא סיכום חודשי.
נשמר ב-aura_metrics 'mail_habits' (Supabase, פרטי) ולא בקובץ ב-repo, שהוא ציבורי. בלי שמות שולחים בלוג."""
from collections import Counter
from datetime import date, datetime, timedelta

import requests

SCAN_DAYS, SCAN_LIMIT = 30, 300
MIN_MAILS = 4  # פחות מזה — אין מספיק כדי ללמוד

def tally(mails: list, bot_read: str = "") -> dict:
    """[{sender, labels}] → {sender: {"n", "read"}}. נפתח = אין UNREAD, ולא הבוט סימן נקרא (bot_read, 27.12)."""
    out = {}
    for m in mails:
        s = out.setdefault(m["sender"], {"n": 0, "read": 0})
        s["n"] += 1
        s["read"] += "UNREAD" not in m["labels"] and not (bot_read and bot_read in m["labels"])
    return out

def habit(senders: dict, sender: str) -> str:
    """מה לכתוב ליד מייל בשביל ה-AI; ריק כשאין מספיק מידע."""
    s = senders.get(sender)
    if not s or s["n"] < MIN_MAILS:
        return ""
    if s["read"] == 0:
        return f"מאור אף פעם לא פותח מיילים מהשולח הזה ({s['n']} בחודש האחרון)"
    if s["read"] >= 0.8 * s["n"]:
        return f"מאור פותח כמעט כל מייל מהשולח הזה ({s['read']} מתוך {s['n']})"
    return ""

def ignored(senders: dict) -> list:
    return sorted((x for x, s in senders.items() if s["n"] >= MIN_MAILS and s["read"] == 0), key=lambda x: -senders[x]["n"])

def month_text(month: date, counts: dict, senders: dict, waiting: int, unsubscribed: list = ()) -> str:
    """counts: {"📬 חשוב": 12, ...} מתוויות Gmail של החודש שעבר."""
    from html import escape
    names = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
    total = sum(s["n"] for s in senders.values())
    lines = [f"‏📬 <b>המייל ב{names[month.month - 1]}</b> · {total} מיילים נשארו (בלי מה שנזרק)"]
    lines += [f"‏{label}: {n}" for label, n in sorted(counts.items(), key=lambda kv: -kv[1]) if n]
    top = Counter({x: s["n"] for x, s in senders.items()}).most_common(5)
    if top:
        lines.append("‏<b>שלחו הכי הרבה:</b> " + " · ".join(f"{escape(x)} ({n})" for x, n in top))
    if waiting:
        lines.append(f"‏⏳ מחכים לתשובה שלך: {waiting}")
    if unsubscribed:  # 27.12: שולח פרסומי שנזרק 3 פעמים בחודש
        lines.append(f"‏🚫 <b>ביטלתי הרשמה ({len(unsubscribed)}):</b> " + " · ".join(escape(x) for x in unsubscribed[:10]))
    skip = ignored(senders)[:5]
    if skip:
        lines.append("‏<b>לא פתחת אף מייל מהם:</b> " + " · ".join(escape(x) for x in skip))
        lines.append("‏<i>לא רוצה אותם? כתוב ליהלי «שם לא חשוב», או לחסום מכרטיס של מייל</i>")
    return "\n".join(lines)

# ── Supabase (aura_metrics) ──
def load(url: str, key: str) -> dict:
    r = requests.get(f"{url}/rest/v1/aura_metrics?key=eq.mail_habits&select=value", timeout=15,
                     headers={"apikey": key, "Authorization": f"Bearer {key}"})
    r.raise_for_status()
    rows = r.json()
    return rows[0]["value"] if rows else {}

def save(url: str, key: str, value: dict) -> None:
    requests.post(f"{url}/rest/v1/aura_metrics", timeout=15,
                  json={"key": "mail_habits", "value": value, "updated_at": datetime.utcnow().isoformat() + "Z"},
                  headers={"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json",
                           "Prefer": "resolution=merge-duplicates,return=minimal"}).raise_for_status()

def due(state: dict, today: date) -> tuple[bool, bool]:
    """(לסרוק היום?, לשלוח סיכום חודשי?) — סריקה פעם ביום; סיכום ב-1 לחודש, פעם אחת."""
    return state.get("day") != today.isoformat(), today.day == 1 and state.get("month_sent") != today.strftime("%Y-%m")

def prev_month(today: date) -> date:
    return (today.replace(day=1) - timedelta(days=1)).replace(day=1)
