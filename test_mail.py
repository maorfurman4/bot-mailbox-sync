"""בדיקות קצרות: python test_mail.py (בלי רשת, בלי Gmail)"""
import os

os.environ.setdefault("DRY_RUN", "1")
import sync_script as m  # noqa: E402

# כתובת השולח מתוך כותרת From
assert m.sender_of('"AliExpress" <ae-msg-notify01@deals.aliexpress.com>') == "ae-msg-notify01@deals.aliexpress.com"
assert m.sender_of("Info@Wolt.com") == "info@wolt.com"

# חסימה: דומיין תופס תת-דומיינים, אבל לא דומיין שרק מכיל את השם
assert m.is_blocked("messages-noreply@linkedin.com")
assert m.is_blocked("noreply@buynotice.alibaba.com")
assert m.is_blocked("aeug-member-benefits29@deals.aliexpress.com")
assert not m.is_blocked("account@notice.aliexpress.com")  # קודי אימות ושינוי סיסמה
assert not m.is_blocked("me@notlinkedin.com")

# הגנה: לפי שולח או לפי נושא
assert m.is_protected("inbal_shahar@mod.gov.il", "אגף השיקום")
assert m.is_protected("aryehlayani426@gmail.com", "דוח ניסוי")
assert m.is_protected("no-reply@accounts.example.com", "Security alert")
assert m.is_protected("account@notice.aliexpress.com", "Your AliExpress Account Password Has Been Changed")
assert m.is_protected("x@shop.com", "חשבונית עבור הזמנתך")
assert not m.is_protected("news@shop.com", "מבצע סוף עונה")

# פרסומת לפי חוק: "פרסומת" בתחילת או בסוף הנושא (חשבונית ש"מכילה דבר פרסומת" באמצע — לא)
assert m.is_ad("פרסומת | אזור מכירת חיסול") and m.is_ad("הבחירה עליכם – הקאשבק עלינו. פרסומת")
assert not m.is_ad("חשבונית מחברת אמישראגז - מכיל דבר פרסומת 26641800 מספר צרכן")

# ההחלטה הסופית: אבטחה > חסימה > פרסומת > הגנה > AI
assert m.decide("messages-noreply@linkedin.com", "LinkedIn digest", "other") == "block"
assert m.decide("security@mail.instagram.com", "New login to Instagram", "junk") == "security"  # אבטחה עוברת חסימה
assert m.decide("security@mail.instagram.com", "Username changed on Instagram", "junk") == "security"  # לפי השולח
assert m.decide("no-reply@mail.instagram.com", "see more in your feed", "other") == "block"
assert m.decide("info@max-finance.co.il", "הבחירה עליכם – הקאשבק עלינו. פרסומת", "junk") == "junk"  # מוגן, אבל פרסומת
assert m.decide("noreply@openai.com", "Your API credit balance has $3.00 remaining", "junk") == "other"
assert m.decide("inbal_shahar@mod.gov.il", "אגף השיקום", "other") == "important"
assert m.decide("sms@afeka.ac.il", "x", "junk") == "junk"  # 27.12: דיוור מערכת של אפקה בלי מילות מפתח — לפח
assert m.decide("news@shop.com", "מבצע", "junk") == "junk"
assert m.decide("noreply@meiavivim.co.il", "חשבון מים תקופתי", "bill") == "bill"
assert m.decide("store@carrefour.co.il", "שובר מתנה", "coupon") == "coupon"
assert m.decide("x@shop.com", "y", "nonsense") == "other"  # קטגוריה לא מוכרת — לא נוגעים

# קישור תשלום: רק לאתר של השולח או לסולק מוכר, ורק אם באמת מופיע במייל
body = "לתשלום: https://pay.meiavivim.co.il/bill?id=1 או https://evil.example/pay"
assert m.safe_pay_link("https://pay.meiavivim.co.il/bill?id=1", "noreply@meiavivim.co.il", body)
assert not m.safe_pay_link("https://evil.example/pay", "noreply@meiavivim.co.il", body)
assert not m.safe_pay_link("https://pay.meiavivim.co.il/other", "noreply@meiavivim.co.il", body)  # לא במייל
assert m.safe_pay_link("https://secure.tranzila.com/x", "invoice@amisragas.co.il", "https://secure.tranzila.com/x")
assert not m.safe_pay_link("לא נמצא", "a@b.co.il", body)

# תאריך יעד לתשלום
assert m.parse_due("05/11/2026") == "2026-11-05"
assert m.parse_due("לא צוין") is None and m.parse_due(None) is None


# ביטול הרשמה: רק One-Click רשמי (RFC 8058)
h = {"List-Unsubscribe": "<mailto:u@x.com>, <https://x.com/u?id=1>", "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"}
assert m.one_click_url(h) == "https://x.com/u?id=1"
assert m.one_click_url({"List-Unsubscribe": "<https://x.com/u>"}) is None  # בלי One-Click — לא נוגעים
assert m.one_click_url({}) is None

# 🏷️ חוקים לפני AI — שולח מוכר או מיון של Gmail, בלי לשלם על טוקנים
assert m.known_category("notifications@github.com", "PR #51", []) == "dev"
assert m.known_category("sms@afeka.ac.il", "יום הבחירות", []) == "studies"
assert m.known_category("googleplay-noreply@google.com", "Order Receipt", []) == "bill"
assert m.known_category("no-reply@accounts.google.com", "Security alert", []) is None  # google.com כללי — לא bill
assert m.known_category("info@wolt.com", "קבלת רכישה", []) == "bill"
assert m.known_category("couriers@mail.wolt.com", "רוצים לטוס למונדיאל 2026?!", []) is None  # שולח קבלות, אבל לא קבלה
assert m.known_category("noreply@dominos.co.il", "החשבונית שלך מדומינו'ס", []) is None  # לא מוכר → AI
assert m.known_category("noreply@bookaflight.co.il", "ההזמנה שלך", []) == "orders"
assert m.known_category("news@shop.com", "מבצע", ["CATEGORY_PROMOTIONS"]) == "ad"  # Gmail כבר מיין
assert m.known_category("info@max-finance.co.il", "פירוט חיובים חודשי", ["CATEGORY_PROMOTIONS"]) == "bill"  # מוכר גובר
assert m.known_category("info@max-finance.co.il", "x", ["CATEGORY_PROMOTIONS"]) == "ad"  # 27.12: פרסומת לפח גם משולח מוגן
assert m.known_category("news@bank.co.il", "חשבונית", ["CATEGORY_PROMOTIONS"]) is None  # מוגן — שואלים AI
assert m.known_category("someone@shop.com", "hello", ["CATEGORY_UPDATES"]) is None
assert m.known_category("aryehlayani426@gmail.com", "(ללא נושא)", []) == "important"  # אנשים פרטיים
assert m.decide("donotreply@digital.gov.il", "מכשיר חדש נקשר לחשבונך", "important") == "security"

# 📥 איפה כל סוג נשאר: (תווית, נשאר בתיבה?)
assert m.placement("important") == ("📬 חשוב", True)
assert m.placement("bill", paid=False) == ("🧾 חשבונות", True)
assert m.placement("bill", paid=True) == ("🧾 חשבונות", False)
assert m.placement("studies") == ("🎓 לימודים", False)  # 27.12: בתיבה רק עם ציון/בחינה
assert m.placement("waiting") == ("⏳ ממתין לתשובה", True)
assert m.placement("security") == ("🔐 אבטחה", True)
assert m.placement("dev") == ("💻 פיתוח", False)
assert m.placement("orders") == ("✈️ הזמנות ונסיעות", False)
assert m.placement("coupon") == ("🎟️ קופונים", False)
assert m.placement("other") == ("📁 כללי", False)

# ⌛ פג תוקף → לפח: כל מה שבאבטחה ובפיתוח אחרי יום; דיוור מערכת של אפקה אחרי יומיים
assert m.EXPIRY_DAYS == {"security": 1, "dev": 1, "studies": 2, "notice": 2}
assert m.is_expired("security", "Your Vercel security code: 448014", "system@vercel.com")
assert m.is_expired("security", "Security alert", "no-reply@accounts.google.com")
assert m.is_expired("dev", "Preview deployment failed for amiret-prep", "notifications@vercel.com")
assert m.is_expired("studies", "יום הבחירות 27.10", "sms@afeka.ac.il")
assert m.is_expired("studies", "x", "afekais.do.not.reply@afeka.ac.il")
assert not m.is_expired("studies", "דוח ניסוי 5", "aryeh.layani@s.afeka.ac.il")  # סטודנט — אדם פרטי
assert not m.is_expired("studies", "'[EXTERNAL] - '", "ramie@afeka.ac.il")      # מרצה שכותב אישית
assert not m.is_expired("studies", "היי מאור", "help@limudnaim.co.il")          # לא אפקה
assert not m.is_expired("important", "x", "sms@afeka.ac.il")

# דיוור מערכת של אפקה → ישר לארכיון; אנשים מאפקה נשארים בתיבה
assert m.is_afeka_system("sms@afeka.ac.il") and m.is_afeka_system("targilim@afeka.ac.il")
assert m.is_afeka_system("helpdesk@afeka.ac.il") and not m.is_afeka_system("batia@afeka.ac.il")
assert m.is_afeka_system("teachingbox@afeka.ac.il") and m.is_afeka_system("learning@afeka.ac.il")  # TeachingBox — לא צריך
assert m.placement("studies", address="sms@afeka.ac.il") == ("🎓 לימודים", False)
assert m.placement("studies", address="ramie@afeka.ac.il") == ("🎓 לימודים", False)  # 27.12: מרצה בלי מילת מפתח — ארכיון
assert m.placement("studies", address="ramie@afeka.ac.il", subject="מועד ב בקורס") == ("🎓 לימודים", True)

# שיחה שענית בה — לא נמחקת ולא "ממתינה לתשובה"
assert m.i_replied([["INBOX"], ["SENT"]]) and not m.i_replied([["INBOX"], ["INBOX", "UNREAD"]])

# ⏳ ממתין לתשובה — רק אדם אמיתי, לא מערכת
assert m.is_person("gash69@gmail.com", "Re:") and m.is_person("inbal_shahar@mod.gov.il", "בוצר לידור")
assert not m.is_person("do_not_reply@maccabi4u.org.il", "x") and not m.is_person("noreply@electiontraining.co.il", "x")
assert not m.is_person("harelinsurance@harel-group.co.il", "הדוח התקופתי שלך בפנסיה")  # שולח עסקי
assert not m.is_person("info@payme.io", "רכישה בוצעה בהצלחה")
assert not m.is_person("inbal_shahar@mod.gov.il", "מענה אוטומטי: אגף השיקום")  # תשובה אוטומטית

# קריאת AI אחת לכמה מיילים — תשובה חלקית או שגויה לא מפילה כלום
assert m.parse_batch({"results": [{"i": 0, "category": "dev"}, {"i": 2, "category": "junk"}, {"i": 9, "category": "x"}]}, 3) == {
    0: "dev", 2: "junk"}
assert m.parse_batch({}, 2) == {}

# 🔀 מיזוג התוויות שלך: מה שה-AI חשב לזבל לא נמחק (רק פרסומת מסומנת או שולח חסום)
assert m.merge_action("junk", "סיכום חודש מאי") == "other"
assert m.merge_action("junk", "פרסומת | מבצע") == "junk"
assert m.merge_action("block", "x") == "block" and m.merge_action("bill", "x") == "bill"
assert m.MERGE_LABELS == ["חיובים[", "split", "הזמנות", "קופוננים קארפור", "רודוס", "הנדסת חשמל", "עוסק פטור", "חשוב", "קופונים"]

# שולחים מוכרים שה-AI פספס
assert m.known_category("service@10bis.co.il", "הזמנת משלוח משופרסל - כלל ארצי", []) is None  # הזמנה, לא חשבון → AI
assert m.known_category("service@10bis.co.il", "חשבונית עבור הזמנתך", []) == "bill"
assert m.known_category("hello@splitwise.com", "'ועד בית 3 חודשים' (₪750.00) added by Maxim a.", []) == "bill"
assert m.known_category("hello@splitwise.com", "Amit Hooberman paid you ₪133.33", []) == "bill"
assert m.known_category("info@payme.io", "רכישה 107059544 בוצעה בהצלחה", []) == "bill"
assert m.known_category("donotreply@pango.co.il", "פרטי עסקת פנגו בחניון", []) == "bill"
assert m.known_category("carmelton@printernet.co.il", "החשבונית החודשית שלך ממנהרות הכרמל", []) == "bill"

# מיקום: מייל חדש שעקף את התיבה בפילטר ישן — חשבון פתוח חוזר לתיבה; במיזוג/סידור ישן לא נוגעים במיקום
assert m.inbox_change(True, ["Label_x"], move=True) == ("INBOX", None)
assert m.inbox_change(False, ["INBOX"], move=True) == (None, "INBOX")
assert m.inbox_change(True, ["INBOX"], move=True) == (None, None)
assert m.inbox_change(False, ["INBOX"], move=False) == (None, None)

# 🏠 Splitwise → "לשלם למקסים — <מה> <החלק שלי> ₪" (לא הסכום הכולל; המיילים האמיתיים מ-30/10/2026)
internet = ("'אינטרנט ' (₪135.00) added by Maxim a.",
            "Hey Maor! Maxim just added “אינטרנט ” to the group “Bulbulim”. October 30, 2026 General אינטרנט "
            "Total: ₪135.00 You owe ₪45.00 View on Splitwise")
power = ("'חשמל ' (₪903.00) added by Maxim a.", "Total: ₪903.00 You owe ₪301.00")
assert m.parse_splitwise(*internet) == ("אינטרנט", "מקסים", 45.0)
assert m.parse_splitwise(*power) == ("חשמל", "מקסים", 301.0)
assert m.parse_splitwise("'ועד בית 3 חודשים' (₪750.00) added by Maxim a.", "You owe ₪1,250.50")[2] == 1250.5
assert m.parse_splitwise("'פיצה' (₪120.00) added by Maxim a.", "Total: ₪120.00 You are owed ₪80.00") is None
assert m.parse_splitwise("Amit Hooberman paid you ₪133.33 on Splitwise", "") is None
assert m.parse_splitwise("Your balance for October", "You owe ₪346.00") is None
assert m.parse_splitwise("'אוכל שישי' (₪649.00) updated by Maxim a.", "You owe ₪200.00") is None
assert m.parse_splitwise("'גז' (₪90.00) added by Amit H.", "no share line")[1:] == ("Amit", None)  # → AI כגיבוי
assert m.fmt(45.0) == "45" and m.fmt(45.5) == "45.5"

# 💸 הוצאות עסק: ספק לפי דומיין + נושא של קבלה; סכום לפי כללים
assert m.business_vendor("noreply@tm.openai.com", "Your OpenAI API account has been funded")[0] == "OpenAI"
assert m.business_vendor("noreply@tm.openai.com", "Your OpenAI API credit balance has $3.00 remaining") is None
assert m.business_vendor("invoice+statements@mail.anthropic.com", "Your receipt from Anthropic, PBC #2195-1239-9910")[:2] == \
    ("Anthropic", "מנוי Claude")
assert m.business_vendor("billing@vercel.com", "Your Vercel invoice")[2] == "🎯 AMIRNET"
assert m.business_vendor("billing@vercel.com", "Payment failed") is None
assert m.business_vendor("shop@wolt.com", "Your receipt") is None  # לא ספק עסקי
assert m.parse_amount("We charged $10.00 to your credit card ending in 3814") == (10.0, "$")
assert m.parse_amount("Receipt from Anthropic, PBC $85.88 Paid on October 24 ... Max plan $100.00 ... Amount paid $85.88") == (85.88, "$")
assert m.parse_amount("סה\"כ לתשלום ₪ 1,200.00") == (1200.0, "₪")
assert m.parse_amount("no money here") is None

# 🧾 חשבונית ב-PDF: ה-PDF עובר להתחלה (אחרת נחתך ב-3000 תווים — מנהרות הכרמל 11/2026); סכום שלא בטקסט — "לא צוין"
mail_part = "החשבונית החודשית שלך מצורפת " + "(Link: https://nmall.printernet.co.il/x) " * 80
body = mail_part + "\n--- PDF (a.pdf) --- סה\"כ כולל מע\"מ 24.16 לא לתשלום"
src = m.bill_text(body)
assert src.startswith("--- PDF") and "24.16" in src and len(src) <= 3000
assert m.bill_text("רק מייל, בלי PDF") == "רק מייל, בלי PDF"
assert m.amount_in_text("24.16", src)
assert m.amount_in_text("24.16", "סהכ 61.42")  # עברית מ-PDF מתהפכת — גם המספר
assert not m.amount_in_text("96", src) and not m.amount_in_text("לא צוין", src)
assert m.amount_in_text("96", "סכום 96.00 ₪")


from datetime import date  # noqa: E402

# ── הסכום הכולל לפי כללים (8.11: 10bis — ה-AI לקח "11" מ"קומה 11"); שורות אמיתיות מ-PyPDF2, בלי פרטים אישיים ──
tenbis = "\n".join(["ןיגב םחנמ ךרד  146 המוק ןואט ילאירזע ,ביבא לת  11 .  דוקימ  6492103",  # הכתובת — לא הסכום
                    'רואית תומכ ריחמ הס "כ', "יצרא ללכ - לסרפוש הדעסממ הנמזה רובע םולשת 1 2.0",
                    'כ"הס 1.69', 'מ"עמ 0.31', 'םולשתל כ"הס 2.0', ":הגופת ךיראת  05/30"])
assert m.total_amount(tenbis) == (2.0, "₪")  # 'סה"כ לתשלום' הפוך — לא 1.69 (לפני מע"מ), לא 11
wolt = "\n".join(["Apple Pay  75.60", "דמי תפעול 18% 1  3.60  3.60", '(סה"כ בש"ח )כולל מע״מ  75.60',
                   'סך נטומע"מ סה"כ', '18% מע"מ  64.07  11.53  75.60', 'ש"ח  16.00  :Wolt+ סך החסכון'])
assert m.total_amount(wolt) == (75.6, "₪")
pappi = '(סה"כ בש"ח )כולל מע״מ  65.10\n18% מע"מ  55.17  9.93  65.102 / 2ש"ח  16.00  :Wolt+ סך החסכון'
assert m.total_amount(pappi) == (65.1, "₪")
assert m.total_amount('סה"כ ILS 75.60 75.60 מסמכי ההזמנה') == (75.6, "₪")  # תקציר המייל של Wolt
assert m.total_amount("Amount paid $85.88 ... Subtotal $100.00") == (85.88, "$")
assert m.total_amount("Subtotal 50.00") is None and m.total_amount("") is None
assert m.issue_date("תאריך הפקה 20:56  06.11.2026") == date(2026, 11, 6)
assert m.issue_date(":ךיראת  07/11/2026 :העש  07:53:04\n:הגופת ךיראת  05/30") == date(2026, 11, 7)
assert m.issue_date("05/30 only") is None
# → בוט הכספים: "וולט · פאפי פסטה"; סוד נגזר מהטוקן; בלי טוקן — כלום
assert m.vendor_label("info@wolt.com", "פאפי פסטה") == "וולט · פאפי פסטה"
assert m.vendor_label("service@10bis.co.il", "תן ביס") == "תן ביס" and m.vendor_label("a@b.com", "X") == "X"
posts = []
_req, _act, _tok = m.requests.post, m.act, m.FINANCE_BOT_TOKEN
m.act = lambda desc, fn, *a, **k: fn(*a, **k)
m.requests.post = lambda url, **k: posts.append((url, k)) or type("R", (), {"ok": True, "status_code": 200})()
m.FINANCE_BOT_TOKEN = ""
m.to_finance("X", 10, date(2026, 11, 6), False, "id1")
assert not posts
m.FINANCE_BOT_TOKEN = "tok"
m.to_finance("וולט · פאפי פסטה", 65.1, date(2026, 11, 6), False, "id1")
url, k = posts[-1]
import hashlib  # noqa: E402
assert url.endswith("?ingest") and k["headers"]["X-Ingest-Secret"] == hashlib.sha256(b"ingest:tok").hexdigest()[:32]
assert k["json"] == {"vendor": "וולט · פאפי פסטה", "amount": 65.1, "date": "2026-11-06", "business": False,
                     "link": m.gmail_link("id1")}
m.requests.post, m.act, m.FINANCE_BOT_TOKEN = _req, _act, _tok

# 🛒 אישור הזמנה באמזון (12.11) — אותו מבנה כמו המייל, בלי פרטים אישיים (מספר הזמנה, סכום וכתובת בדויים)
amazon = "\n".join(["Your Orders", "", "    thanks for your order!", "Ordered", "", "Shipped", "", "Out for delivery", "",
                     "Delivered", "", "Arriving November 24", "", "Order #", "111-0000000-0000001", "",
                     "View or edit order", "https://www.amazon.com/your-orders/order-details?orderID=111-0000000-0000001",
                     "", "Grand Total:", "123.45 ILS", "", "(866) 216-1075 410 Terry Avenue N., Seattle, WA 98109"])
amazon_subject = "Ordered 3 items: Electronics, Kitchen & Dining"
assert m.total_amount(amazon) == (123.45, "₪")  # "Grand Total:" ושורה אחריה — לא 866/410
assert m.total_amount("Grand Total:\n$45.00") == (45.0, "$")  # המטבע בשורה של המספר
assert m.order_number(amazon) == "111-0000000-0000001"
assert m.order_number("אישור הזמנה מספר: 778899") == "778899" and m.order_number("no order here") is None
assert m.is_order("auto-confirm@amazon.com", amazon_subject)
assert m.is_order("shop@ksp.co.il", "אישור הזמנה מספר 778899")
for subject in ("Shipped: Your Amazon order", "Out for delivery: 3 items", "Delivered: Your package", "Your refund",
                "Your order has been cancelled", "הזמנתך נשלחה"):
    assert not m.is_order("shipment-tracking@amazon.com", subject), subject
assert not m.is_order("noreply@elal.co.il", "Your order confirmation")  # טיסות — ✈️ בלי הצעה
assert not m.is_order("a@b.com", "Your flight booking — order confirmation")
assert not m.is_order("billing@vercel.com", "Your order receipt")  # הוצאת עסק — כבר נשלחת לחוד
assert m.shop_name("Amazon.com <auto-confirm@amazon.com>", "auto-confirm@amazon.com") == "Amazon"
assert m.shop_name("", "orders@ksp.co.il") == "ksp"

class FakeGmail:  # users().messages().get(...).execute() / list(...).execute()
    def __init__(self, full, done=()):
        self.full, self.done = full, list(done)
    def users(self): return self
    def messages(self): return self
    def get(self, userId, id, **k):
        return type("X", (), {"execute": lambda _s: self.full if id == "new" else next(d for d in self.done if d["id"] == id)})()
    def list(self, **k):
        return type("X", (), {"execute": lambda _s: {"messages": [{"id": d["id"]} for d in self.done]}})()

sent = []
_tf, _eb = m.to_finance, m.extract_body
m.to_finance = lambda *a: sent.append(a)
m.extract_body = lambda gmail, msg_id, payload, snippet="": amazon
mail = {"id": "new", "from": "Amazon.com <auto-confirm@amazon.com>", "sender": "auto-confirm@amazon.com",
        "subject": amazon_subject, "snippet": amazon_subject}
full = {"payload": {}, "internalDate": "1794493421000"}
assert m.handle_order(FakeGmail(full), mail)
assert sent[-1][:4] == ("Amazon · הזמנה אונליין", 123.45, date(2026, 11, 12), False)
assert not m.handle_order(FakeGmail(full), mail)  # אותו מספר הזמנה באותה ריצה — לא פעמיים
m.SEEN_ORDERS.clear()
older = {"id": "old", "internalDate": "1794400000000",
         "payload": {"headers": [{"name": "From", "value": "auto-confirm@amazon.com"}, {"name": "Subject", "value": amazon_subject}]}}
shipped = {**older, "payload": {"headers": [{"name": "From", "value": "shipment-tracking@amazon.com"},
                                            {"name": "Subject", "value": "Shipped: 3 items"}]}}
assert not m.handle_order(FakeGmail(full, [older]), mail)  # אישור קודם (ריצה קודמת) עם אותו מספר
assert m.handle_order(FakeGmail(full, [shipped]), mail)  # מייל משלוח עם המספר — לא נחשב הצעה קודמת
m.SEEN_ORDERS.clear()
m.extract_body = lambda *a, **k: "Order # 111-0000000-0000002 thanks"  # בלי סכום — אין הצעה
assert not m.handle_order(FakeGmail(full), mail)
m.to_finance, m.extract_body = _tf, _eb
m.SEEN_ORDERS.clear()
print("ok")

# 💱 שער דולר: השער היציג של בנק ישראל בכל ריצה; תקלה או ערך מוזר — ברירת המחדל (25.11: $100 של Claude יצא 370 ₪ בשער קבוע 3.7)
class _R:
    def __init__(self, body): self.body = body
    def raise_for_status(self): pass
    def json(self): return self.body
assert m.usd_rate(lambda *a, **k: _R({"currentExchangeRate": 3.38})) == 3.38
assert round(100 * m.usd_rate(lambda *a, **k: _R({"currentExchangeRate": 3.38}))) == 338  # לא 370
def _down(*a, **k): raise OSError("offline")
assert m.usd_rate(_down) == m.rules.USD_TO_ILS
assert m.usd_rate(lambda *a, **k: _R({"currentExchangeRate": 0.0})) == m.rules.USD_TO_ILS
assert m.usd_rate(lambda *a, **k: _R({})) == m.rules.USD_TO_ILS
CSV = ("CY,UNIT_MEASURE,DATA_TYPE,TIME_PERIOD,OBS_VALUE,RELEASE_STATUS\n"
       "RER_USD_ILS,D,USD,2026-11-27,3.293,YP\n")
class _T:
    text = CSV
    def raise_for_status(self): pass
def _main_down(url, **k):  # 30.11: boi.org.il timed out from GitHub → the statistics CSV
    if "boi.org.il/PublicApi" in url:
        raise OSError("connect timeout")
    return _T()
assert m.usd_rate(_main_down) == 3.293
assert m._csv_rate(CSV) == 3.293
print("✅ USD rate")

# ── 27.11: a long run of digits is an invoice number, not a sum (Delta: "7921317335 ₪") ──
assert m.total_amount('סה"כ לתשלום 7921317335') is None
assert m.total_amount('חשבונית 7921317335\nסה"כ לתשלום 89.90') == (89.9, "₪")
assert not m.amount_in_text("7921317335", "מספר לקוח 7921317335") and m.amount_in_text("123456", "123456")

# ── 27.11: a bill to pay → the finance bot (kind bill_due), not the receipts bot; a receipt stays with the receipts bot ──
class _G:  # gmail stub: users().messages().get(...).execute()
    def __getattr__(self, _):
        return lambda *a, **k: self
    def execute(self):
        return {"payload": {}, "internalDate": "0", "items": []}
_saved = {k: getattr(m, k) for k in ("extract_body", "ask_ai", "finance_post", "send_receipt", "FINANCE_BOT_TOKEN", "act")}
_posts, _receipts = [], []
m.extract_body = lambda *a: "חשבון מקסים אינסטלטור\nסה\"כ לתשלום 450"
m.finance_post = lambda what, p: _posts.append(p)
m.send_receipt = lambda *a: _receipts.append(a)
m.act = lambda *a, **k: None
m.FINANCE_BOT_TOKEN = "x"
_mail = {"id": "abc", "sender": "maxim@example.com", "snippet": "", "subject": "חשבון"}
m.ask_ai = lambda prompt: {"merchant": "מקסים", "amount": "450", "currency": "₪", "is_paid": False, "due_date": "lo"}
assert m.handle_bill(_G(), _G(), _mail) is False and not _receipts
assert _posts[-1]["kind"] == "bill_due" and _posts[-1]["amount"] == "450" and _posts[-1]["vendor"] == "מקסים"
m.ask_ai = lambda prompt: {"merchant": "רותי", "amount": "לא צוין", "currency": "לא צוין", "is_paid": False}
m.extract_body = lambda *a: "חשבון לנובמבר"
m.handle_bill(_G(), _G(), _mail)
assert _posts[-1]["amount"] is None and _posts[-1]["currency"] == "₪"
m.ask_ai = lambda prompt: {"merchant": "דלתא", "amount": "120", "currency": "₪", "is_paid": True}
m.extract_body = lambda *a: "קבלה\nסה\"כ לתשלום 120"
_n = len(_posts)
assert m.handle_bill(_G(), _G(), {**_mail, "sender": "x@delta.co.il"}) is True and len(_receipts) == 1
m.FINANCE_BOT_TOKEN = ""  # no finance bot → an open bill still reaches the receipts bot
m.ask_ai = lambda prompt: {"merchant": "מקסים", "amount": "450", "is_paid": False}
m.handle_bill(_G(), _G(), _mail)
assert len(_receipts) == 2
# 6.12: iCount PDF מפורק לשורות — הכלל לא מוצא סה"כ, סכום ה-AI שכתוב בטקסט עובר לבוט הכספים
m.FINANCE_BOT_TOKEN = "x"
m.extract_body = lambda *a: 'חשבונית מס קבלה\nכ\n"\nהס\n₪\n74\n.00\nתועצמאב\nםלוש'
assert m.total_amount(m.extract_body()) is None
m.ask_ai = lambda prompt: {"merchant": "MyNames", "amount": "74.00", "currency": "₪", "is_paid": True}
_n = len(_posts)
assert m.handle_bill(_G(), _G(), {**_mail, "sender": "outgoing@icount.co.il"}) is True
assert len(_posts) == _n + 1 and _posts[-1]["amount"] == 74.0 and "kind" not in _posts[-1]
m.ask_ai = lambda prompt: {"merchant": "MyNames", "amount": "99", "currency": "₪", "is_paid": True}  # לא בטקסט → לא נשלח
_n = len(_posts)
m.handle_bill(_G(), _G(), {**_mail, "sender": "outgoing@icount.co.il"})
assert len(_posts) == _n
# דומינו'ס: ה-AI אמר "לא שולם" — הכלל קובע ששולם, ולא נשלח "חשבון לתשלום"
m.extract_body = lambda *a: "מצ\"ב חשבונית בעבור הזמנתך"
m.ask_ai = lambda prompt: {"merchant": "דומינו'ס", "amount": "לא צוין", "currency": "₪", "is_paid": False}
_n = len(_posts)
assert m.handle_bill(_G(), _G(), {**_mail, "sender": "noreply@dominos.co.il"}) is True and len(_posts) == _n
for k, v in _saved.items():
    setattr(m, k, v)
print("bills ok")

# 🧭 ניתוב 6.12 (מאור): monday לפח, פרסומת בסוגריים, ניוזלטר של שולח מוכר, כסף מאפקה, 📄 מסמכים, 🔔 התראות
assert m.decide("notifications@monday.com", 'מחר: "שיעורי בית"', "studies") == "block"
assert m.is_ad("6 סיבות לטוס עם Book a flight בדצמבר (פרסומת)")
assert m.known_category("hello@news.planetcinema.co.il", "מאור, חנוכה בפלאנט", []) is None
assert m.known_category("newsletter@bookaflight.co.il", "סילבסטר בחו״ל", []) is None
assert m.known_category("noreply@bookaflight.co.il", "ההזמנה שלך", []) == "orders"
assert m.known_category("ifatw@afeka.ac.il", "קבלה מצורפת", []) == "bill"
assert m.known_category("noreply@taxes.gov.il", "תזכורת לתיאום מס", []) == "important"  # 27.12: gov.il תמיד חשוב, בלי AI
assert m.decide("noreply@taxes.gov.il", "x", "other") == "important"
assert m.known_category("harelinsurance@harel-group.co.il", "הדוח התקופתי שלך בפנסיה", []) == "docs"
assert m.placement("docs") == ("📄 מסמכים", False) and m.placement("notice") == ("🔔 התראות", False)
assert m.known_category("notice@info.aliexpress.com", "יש לך הודעות ממוכרים", []) == "notice"
assert m.decide("noreply@tm.openai.com", "Your OpenAI API credit balance has $3.00 remaining", "notice") == "notice"
assert m.decide("friend@gmail.com", "hey", "notice") == "important"    # אדם — לא נמחק אחרי יומיים
assert m.decide("info@leumi.co.il", "עדכון", "notice") == "other"      # בנק — לא נמחק
assert m.is_expired("notice", "x", "noreply@tm.openai.com")
assert not m.is_expired("studies", "הופק עבורך מסמך חדש מסוג אישור", "sms@afeka.ac.il")
assert m.parse_batch({"results": [{"i": 0, "category": "docs"}, {"i": 1, "category": "notice"}]}, 2) == {0: "docs", 1: "notice"}
print("routing ok")

# ⏳ ממתין לתשובה (17.12): רק אדם ששואל משהו, בתיבה, עד 30 יום, בלי כותרות של רשימת תפוצה
NOW = 1_800_000_000_000
def W(snippet, subject="נושא", sender="dana.cohen@gmail.com", days=5, headers=None, inbox=True):
    return {"headers": headers or {}, "sender": sender, "subject": subject, "snippet": snippet,
            "labels": ["INBOX"] if inbox else [], "date_ms": NOW - days * 86_400_000}
assert m.waiting_for_reply(W("יש עוד מספר או דרך ליצור איתו קשר?"), NOW)
assert m.waiting_for_reply(W("אשמח אם תשלח לי את הקובץ"), NOW)
assert m.waiting_for_reply(W("Could you send the form by Sunday"), NOW)
assert not m.waiting_for_reply(W("בדיקה בדיקה"), NOW)                                   # בדיקה
assert not m.waiting_for_reply(W(""), NOW)                                              # תמונות בלי טקסט
assert not m.waiting_for_reply(W("לחיצה אחת ואפשר להתחיל. רק לאשר את הכתובת"), NOW)     # אישור חשבון אוטומטי
assert not m.waiting_for_reply(W("אשמח לתשובה?", headers={"List-Unsubscribe": "<x>"}), NOW)  # רשימת תפוצה
assert not m.waiting_for_reply(W("אשמח לתשובה?", days=120), NOW)                        # ישן מדי
assert not m.waiting_for_reply(W("אשמח לתשובה?", inbox=False), NOW)                     # כבר בארכיון
assert not m.waiting_for_reply(W("can you?", sender="noreply@shop.com"), NOW)           # לא אדם
print("waiting ok")

# ⏳ פריט לרשימת הבוקר של יהלי
it = m.waiting_item({"from": '"דנה כהן" <dana.cohen@gmail.com>', "sender": "dana.cohen@gmail.com", "subject": "שאלה", "thread": "abc",
                     "date_ms": NOW - 4 * 86_400_000}, NOW)
assert it == {"subject": "שאלה", "from": "דנה כהן", "days": 4, "url": "https://mail.google.com/mail/u/0/#inbox/abc"}, it
m.share_waiting([it])  # DRY_RUN: no network, no error
print("waiting item ok")

# 27.12 המפרט — 🛡️ השומר: לא נזרקים לעולם
assert m.guard("x@afeka.ac.il", "פורסם ציון בקורס") == ("studies", True)
assert m.guard("x@afeka.ac.il", "מפגש בוגרים") is None
assert m.guard("a@mod.gov.il", "עדכון") == ("important", True)
assert m.guard("noReply@postil.co.il".lower(), "הודעה על משלוח שמספרו RS0000000000IL") == ("orders", False)
assert m.guard("id_amilut@postil.com", "RN0048691326Y - מספר מעקב", "המשלוח נדרש לאישור ויתכנו עלויות שחרור") == ("orders", True)
assert m.guard("transaction@notice.aliexpress.com", "חבילה מס' GH001495107: עם חברת המשלוחים המקומית") == ("orders", False)
assert m.guard("transaction@notice.aliexpress.com", "הזמנה מס' 1124707346340240: אושרה") is None  # הזמנה, לא משלוח
assert m.guard("shop@example.com", "Your package AB123456789CD has shipped") == ("orders", False)
assert m.guard("shop@example.com", "SALE2026 50% off") is None
assert m.decide("a@mod.gov.il", "מבצע", "junk") == "important"                     # gov.il גובר על "זבל"
assert m.decide("transaction@notice.aliexpress.com", "חבילה מס' PH8004499707: במדינה", "notice") == "orders"  # לא 🔔 (נמחק)
assert m.known_category("a@mod.gov.il", "הודעה", ["CATEGORY_PROMOTIONS"]) == "important"
assert m.placement("orders", address="id_amilut@postil.com", subject="RN0048691326Y", snippet="נדרש לאישור") == ("✈️ הזמנות ונסיעות", True)
assert m.placement("orders", address="shop@example.com", subject="ההזמנה שלך") == ("✈️ הזמנות ונסיעות", False)

# 27.12 — לזרוק בכוונה
assert m.decide("no-reply@accounts.google.com", "Security alert: new sign-in on Mac", "security") == "junk"
assert m.decide("no-reply@accounts.google.com", "Suspicious sign-in attempt blocked", "security") == "security"
assert m.decide("account-security-noreply@accountprotection.microsoft.com", "פעילות כניסה לא שגרתית בחשבון Microsoft", "security") == "security"
assert m.decide("no-reply@accounts.google.com", "Security alert", "security", "זיהינו כניסה חשודה") == "security"  # לפי התקציר
assert m.decide("account-security-noreply@accountprotection.microsoft.com", "Microsoft account security code", "security") == "junk"
assert m.decide("donotreply@digital.gov.il", "מכשיר חדש נקשר לחשבונך", "important") == "security"  # לא Google/Microsoft
assert m.decide("notifications@vercel.com", "Preview deployment ready", "dev") == "junk"
assert m.decide("notifications@vercel.com", "Failed production deployment", "dev") == "dev"
assert m.decide("invoice+statements@vercel.com", "Your receipt from Vercel", "dev") == "dev"   # חשבונית → בוט הכספים
assert m.decide("system@vercel.com", "Your Vercel security code: 448014", "security") == "junk"
assert m.decide("notifications@github.com", "PR #51", "dev") == "block"
assert m.decide("teachingbox@afeka.ac.il", "חומר חדש בקורס", "studies") == "junk"
assert m.decide("teachingbox@afeka.ac.il", "פורסמו ציוני הבחינה", "studies") == "studies"   # השומר גובר
assert m.decide("lecturer@afeka.ac.il", "חומר לשבוע הבא", "studies") == "studies"         # אדם — ארכיון, לא פח
assert m.known_category("info@wolt.com", "20% הנחה הערב", ["CATEGORY_PROMOTIONS"]) == "ad"
assert m.decide("mirsham@afeka.ac.il", "מפגש ללא עלות לבוגרים", "ad") == "junk"  # פרסומת גוברת על הגנה
assert m.known_category("info@wolt.com", "הקבלה שלך", ["CATEGORY_PROMOTIONS"]) == "bill"
assert m.decide("ae-item-radar01@newarrival.aliexpress.com", "new for you", "other") == "block"
assert m.decide("promotion@aliexpress.com", "sale", "other") == "block"
assert m.placement("dev", address="notifications@vercel.com", subject="Failed production deployment") == ("💻 פיתוח", True)

# 27.12 — ארכיון = נקרא; ביטול הרשמה בפעם השלישית בחודש
assert m.archive_body(["L"], ["UNREAD", "INBOX"], "R") == {"addLabelIds": ["L", "R"], "removeLabelIds": ["INBOX", "UNREAD"]}
assert m.archive_body(["L"], ["INBOX"], "R") == {"addLabelIds": ["L"], "removeLabelIds": ["INBOX"]}  # מאור כבר קרא
assert m.archive_body([], ["UNREAD"], "<dry>") == {"addLabelIds": [], "removeLabelIds": ["INBOX", "UNREAD"]}
assert m.should_unsubscribe(2, False, True) and not m.should_unsubscribe(1, False, True)
assert not m.should_unsubscribe(5, True, True) and not m.should_unsubscribe(5, False, False)
print("spec 27.12 ok")

# 27.12 — כפילויות: אותו מספר מעקב ואותו סטטוס = חזרה; סטטוס אחר = חדש
a = m.dedup_key("t@notice.aliexpress.com", "חבילה מס' RN0048850866Y: במדינה/באזור שלכם")
assert a == m.dedup_key("t@notice.aliexpress.com", "חבילה מס' RN0048850866Y: במדינה/באזור שלכם", "עוד טקסט")
assert a != m.dedup_key("t@notice.aliexpress.com", "חבילה מס' RN0048850866Y: נמסרה")
assert m.dedup_key("n@shop.com", "Re: Weekly  Update") == m.dedup_key("n@shop.com", "weekly update")
assert m.dedup_key("n@shop.com", "Your code 123456") != m.dedup_key("n@shop.com", "Your code 654321")
mk = lambda s, subj: {"sender": s, "subject": subj, "snippet": ""}  # noqa: E731
assert not m.can_dedup(mk("friend@gmail.com", "שאלה"))                 # אדם
assert not m.can_dedup(mk("a@mod.gov.il", "עדכון"))                    # השומר
assert m.can_dedup(mk("t@notice.aliexpress.com", "חבילה מס' RN0048850866Y: במדינה"))  # משלוח — כן נבדק
assert not m.can_dedup(mk("info@wolt.com", "הקבלה שלך"))               # קבלה
assert m.can_dedup(mk("news@shop.com", "Weekly update"))
assert not m.can_dedup(mk("lecturer@afeka.ac.il", "Re: '[EXTERNAL] - '"))       # מרצה עונה — לא כפילות
assert not m.can_dedup(mk("x@accountprotection.microsoft.com", "פעילות כניסה לא שגרתית"))  # חריגה אמיתית
m.SEEN_KEYS.clear()
assert not m.is_repeat(None, {**mk("news@shop.com", "Weekly update"), "id": "1"}, "<dry>")
assert m.is_repeat(None, {**mk("news@shop.com", "weekly update"), "id": "2"}, "<dry>")  # באותה ריצה
assert not m.is_repeat(None, {**mk("news@shop.com", "Weekly update"), "id": "1"}, "<dry>")  # אותו מייל פעמיים
assert not m.can_dedup({"sender": "id_amilut@postil.com", "subject": "RN0048691326Y - מספר מעקב", "snippet": "נדרש לאישור"})
m.SEEN_KEYS.clear()
print("dedup ok")

# 27.12 — דדליין: תזכורת יומיים ויום לפני, ויציאה מהתיבה יום אחרי
b = m.deadline_body("mid1", "💳 לשלם", "2027-01-10")
assert b["reminders"] == {"useDefault": False, "overrides": [{"method": "popup", "minutes": 2880}, {"method": "popup", "minutes": 1440}]}
assert b["start"] == {"date": "2027-01-10"} and b["end"] == {"date": "2027-01-11"}
assert b["extendedProperties"]["private"]["mailbot"] == "mid1"
from datetime import date as _d  # noqa: E402
ev = lambda mid, day: {"start": {"date": day}, "extendedProperties": {"private": {"mailbot": mid}}}  # noqa: E731
assert m.past_deadlines([ev("a", "2027-01-10"), ev("b", "2027-01-11"), {"start": {"date": "2027-01-01"}}], _d(2027, 1, 12)) == ["a"]

# 27.12 — ⏳ מייל ששלחת ואין עליו תשובה 3 עד 30 ימים
D = 86_400_000
now = 100 * D
sent = lambda to, days, text="אפשר לבדוק?": {"labelIds": ["SENT"], "internalDate": str(now - days * D), "snippet": text,  # noqa: E731
                                            "payload": {"headers": [{"name": "To", "value": to}]}}
assert m.awaiting_reply([sent("dana@example.com", 4)], "me@x.com", now)
assert not m.awaiting_reply([sent("dana@example.com", 1)], "me@x.com", now)          # עוד לא 3 ימים
assert not m.awaiting_reply([sent("dana@example.com", 40)], "me@x.com", now)         # יותר מ-30
assert not m.awaiting_reply([sent("me@x.com", 4)], "me@x.com", now)                  # לעצמך
assert not m.awaiting_reply([sent("noreply@shop.com", 4)], "me@x.com", now)          # noreply
assert not m.awaiting_reply([sent("dana@example.com", 5), {"labelIds": ["INBOX"], "internalDate": str(now)}], "me@x.com", now)  # ענו
assert not m.awaiting_reply([sent("dana@example.com", 4, "Video File IMG_1.mov")], "me@x.com", now)  # קובץ, לא שאלה
print("deadline + waiting ok")

# 1.1.27 — ביקורת התיבה: קרדיט לא לפח, שינוי מערכת באפקה ל-🎓, חלון מחלוקת ב-AliExpress, ניוזלטר "אבטחה"
assert m.decide("noreply@shop.com", "Your $10 credit expires Dec 31", "ad", "") == "coupon"
assert m.decide("info@shop.com", "הגיפט קארד הגיע", "bill", "") == "coupon"
assert m.decide("service@paypal.co.il", "קבלה על החזר כספי", "bill", "") == "bill"       # refund נשאר קבלה
assert m.decide("promotion@aliexpress.com", "gift card deals", "ad", "") == "block"     # חסום גובר
assert m.placement("coupon") == ("🎟️ קופונים", False)
assert m.decide("teachingbox@afeka.ac.il", 'ד"ר כהן - דחיה חד פעמית', "studies", "") == "studies"
assert m.placement("studies", address="teachingbox@afeka.ac.il", subject='ד"ר כהן - החזר חד פעמי')[1]
assert m.decide("teachingbox@afeka.ac.il", "הודעה כללית", "studies", "") == "junk"
assert m.decide("transaction@notice.aliexpress.com", "הזמנה 123: בהמתנה לאישור", "notice", "") == "important"
assert m.placement("important", address="transaction@notice.aliexpress.com", subject="הזמנה 123: בהמתנה לאישור") == ("📬 חשוב", False)
assert m.placement("important", address="x@taxes.gov.il", subject="מכתב")[1]  # gov.il עדיין בתיבה
assert m.decide("transaction@notice.aliexpress.com", "הזמנה 123: איך הלך?", "notice", "") == "junk"
assert m.decide("parcel@il-service.cainiao.com", "Parcel waiting", "important", "נא לאסוף את החבילה") == "orders"
assert m.decide("security@saas.com", "Five-minute security checks to do today", "security", "", bulk=True) == "junk"
assert m.decide("security@saas.com", "Your password was reset", "security", "", bulk=True) == "security"
assert m.decide("security@saas.com", "Five-minute security checks to do today", "security", "") == "security"  # לא רשימת תפוצה
assert m._matches("donotreply@moovit-pango.co.il", m.rules.AUTO_PAID)

class _G:  # Gmail מזויף: fetch מחזיר תוצאה רק לשאילתה מהנמען אחרי ההודעה
    def __init__(self, hit): self.hit = hit
calls = []
_fetch = m.fetch
m.fetch = lambda g, q, n, labels=None: (calls.append(q) or ([{"id": "x"}] if g.hit else []))
last = sent("dana@example.com", 4)
assert m.answered_elsewhere(_G(True), last, "me@x.com") and "from:(dana@example.com)" in calls[-1]
assert not m.answered_elsewhere(_G(False), last, "me@x.com")
assert not m.answered_elsewhere(_G(True), sent("me@x.com", 4), "me@x.com")  # לעצמך — אין נמען
m.fetch = _fetch
print("audit 1.1 ok")

# 1.1.27 — רשת ביטחון: משלוח עם מספר מעקב, או חברת משלוחים עם איסוף/מכס/בעיה — לא לפח, גם לא ככפילות
nt = lambda a, sub, sn="": m.never_trash({"sender": a, "subject": sub, "snippet": sn})  # noqa: E731
assert nt("noreply@postil.co.il", "הודעה על משלוח שמספרו RS0000000000IL", "פתיחת הדיוור בדפדפן") == "orders"
assert nt("parcel@il-service.cainiao.com", "Parcel update", "המשלוח עוכב") == "orders"
assert nt("noreply@postil.co.il", "סקר שביעות רצון") is None
assert nt("teachingbox@afeka.ac.il", 'ד"ר כהן - דחיה חד פעמית') == "studies"
assert nt("news@shop.com", "Weekly update") is None
log, st = [], {k: 0 for k in ("junk", "deduped", "archived", "unsubscribed")}
_act, _lid, _hl = m.act, m.label_id, m.hidden_label
m.act = lambda d, fn, *a, **k: log.append(d)
m.label_id = m.hidden_label = lambda g, *a: "<dry>"
class _Msgs:
    def modify(self, **k): return self
    def trash(self, **k): return self
    def execute(self): return None
class _GM:
    def users(self): return self
    def messages(self): return _Msgs()
ship = {"id": "1", "sender": "noreply@postil.co.il", "subject": "משלוח RS0000000000IL", "snippet": "", "labels": [], "headers": {}}
assert m.junk(_GM(), ship, set(), st, silent=True, reason="repeat") is False and st["archived"] == 1 and "kept, not trashed (repeat)" in log[-1]
news = {"id": "2", "sender": "news@shop.com", "subject": "Weekly update", "snippet": "", "labels": [], "headers": {}}
assert m.junk(_GM(), news, set(), st, reason="junk ← ad") is True and st["junk"] == 1 and log[-1].startswith("trash (junk ← ad)")
m.act, m.label_id, m.hidden_label = _act, _lid, _hl
print("never-trash ok")
