"""📈 הרגלי מייל וסיכום חודשי: python test_habits.py. נתונים מומצאים — ה-repo ציבורי."""
import os
from datetime import date
os.environ["DRY_RUN"] = "1"
os.environ.setdefault("AURA_REPORT", "off")
import habits as H  # noqa: E402
import sync_script as m  # noqa: E402

mails = [{"sender": "news@shop.example", "labels": ["UNREAD", "INBOX"]}] * 6 + \
        [{"sender": "dana@uni.example", "labels": ["INBOX"]}] * 4 + [{"sender": "dana@uni.example", "labels": ["UNREAD"]}] + \
        [{"sender": "rare@x.example", "labels": []}] * 2
S = H.tally(mails)
assert S["news@shop.example"] == {"n": 6, "read": 0} and S["dana@uni.example"] == {"n": 5, "read": 4}
assert "אף פעם לא פותח" in H.habit(S, "news@shop.example") and "4 מתוך 5" in H.habit(S, "dana@uni.example")
assert H.habit(S, "rare@x.example") == "" and H.habit(S, "unknown@x.example") == ""   # מעט מדי / לא מוכר
assert H.ignored(S) == ["news@shop.example"]
assert H.due({}, date(2026, 12, 17)) == (True, False)
assert H.due({"day": "2026-12-17"}, date(2026, 12, 17)) == (False, False)
assert H.due({"day": "2026-12-31"}, date(2027, 1, 1)) == (True, True)
assert H.due({"day": "2027-01-01", "month_sent": "2027-01"}, date(2027, 1, 1)) == (False, False)
assert H.prev_month(date(2027, 1, 1)) == date(2026, 12, 1)
t = H.month_text(date(2026, 12, 1), {"📬 חשוב": 12, "🧾 חשבונות": 5, "📁 כללי": 0}, S, 2)
assert "המייל בדצמבר" in t and "13 מיילים" in t and "📬 חשוב: 12" in t and "📁 כללי" not in t and "מחכים לתשובה שלך: 2" in t
assert t.index("📬 חשוב") < t.index("🧾 חשבונות") and "לא פתחת אף מייל מהם:</b> news@shop.example" in t

# הממיין החכם רואה את ההרגל ליד המייל
seen = []
m.ask_ai = lambda prompt: seen.append(prompt) or {"results": [{"i": 0, "category": "notice"}]}
m.HABITS.clear(); m.HABITS.update(S)
res = {}
m.classify_ai([{"id": "a", "from": "Shop <news@shop.example>", "sender": "news@shop.example", "subject": "s", "snippet": "x"}], res)
assert "הרגל: מאור אף פעם לא פותח" in seen[0] and res == {"a": "notice"}

# learn_habits: סורק פעם ביום, שולח סיכום ב-1 לחודש, ולא נופל כשהרשת נופלת
class G:
    def __init__(self): self.calls = []
    def users(self): return self
    def messages(self): return self
    def labels(self): return self
    def list(self, **kw):
        self.calls.append(kw); return self
    def get(self, **kw):
        self.calls.append(kw); return self
    def execute(self):
        kw = self.calls[-1]
        if "id" in kw:
            return {"payload": {"headers": [{"name": "From", "value": "Shop <news@shop.example>"}]}, "labelIds": ["UNREAD"]}
        if kw.get("q", "").startswith("newer_than"):
            return {"messages": [{"id": str(i)} for i in range(5)]}
        return {"resultSizeEstimate": 3, "labels": []}
import aura_report  # noqa: E402
aura_report._config = lambda: ("https://sb.example", "k")
state, sent = {}, []
H.load = lambda url, key: dict(state)
m.act = lambda desc, fn, *a, **k: sent.append(a[2] if len(a) > 2 else desc)
g = G()
m.learn_habits(g, date(2026, 12, 17))
assert m.HABITS == {"news@shop.example": {"n": 5, "read": 0}} and sent == []
state = {"day": "2027-01-01", "senders": {"news@shop.example": {"n": 5, "read": 0}}}
m.learn_habits(G(), date(2027, 1, 1))
assert len(sent) == 1 and "המייל בדצמבר" in sent[0] and "📬 חשוב: 3" in sent[0]
H.load = lambda url, key: (_ for _ in ()).throw(RuntimeError("supabase down"))
before = len(m.FAILURES)
m.learn_habits(G(), date(2027, 1, 2))
assert len(m.FAILURES) == before + 1 and "הרגלי מייל" in m.FAILURES[-1]
print("habits ok")

# 27.12: מה שהבוט סימן כנקרא (בארכיון/בפח) לא נחשב "נפתח"
assert H.tally([{"sender": "a@x.com", "labels": ["R"]}, {"sender": "a@x.com", "labels": []}], "R") == {"a@x.com": {"n": 2, "read": 1}}
print("bot read ok")

t = H.month_text(date(2026, 12, 1), {}, {}, 0, ["news@shop.com"])
assert "ביטלתי הרשמה (1)" in t and "news@shop.com" in t
assert "ביטלתי" not in H.month_text(date(2026, 12, 1), {}, {}, 0)
print("unsub summary ok")
