"""
חוקי השולחים של מנהל המייל. כתובת או דומיין; דומיין תופס גם תת-דומיינים
("linkedin.com" תופס messages-noreply@linkedin.com, "gov.il" תופס mod.gov.il).
"""

# 🚫 נחסמים תמיד: לפח + ביטול הרשמה (רק בכפתור Unsubscribe הרשמי של השולח)
BLOCK = [
    "deals.aliexpress.com",      # פרסומות עלי אקספרס (לא account@notice — שם קודי אימות)
    "alibaba.com",
    "linkedin.com",
    "facebookmail.com",
    "mail.instagram.com",
    "info.trenitalia.it",
    "newarrival.aliexpress.com",  # 27.12 מפרט: "מוצרים חדשים" של עלי אקספרס
    "promotion@aliexpress.com",
]

# 🗑️ לפח בלי ביטול הרשמה (6.12, מאור: התראות monday כבר ביהלי וב-monday — המייל רק כפילות). גם הישנות שבתיבה
TRASH = ["notifications@monday.com", "github.com"]  # 27.12: ההתראות במייל כבויות בגיטהאב

# 🔐 התראות אבטחה עוברות גם שולח חסום (למשל security@mail.instagram.com)
SECURITY_SUBJECT = r"security|sign.?in|password|verif|login|new device|אבטח|סיסמ|אימות|התחברות|מכשיר חדש"
# 🎓 דיוור מערכת של אפקה — לארכיון מיד, לפח אחרי 48 שעות. אנשים (מרצים, סטודנטים ב-s.afeka.ac.il) — לא
AFEKA_SYSTEM = ["sms", "afekais.do.not.reply", "targilim", "helpdesk", "teachingbox", "learning"]

# 🎓 מייל כספי מאפקה (קבלה, שכר לימוד) → רואה החשבון, לא "לימודים"
AFEKA_MONEY = r"קבלה|חשבונית|שכר לימוד|תשלום|receipt|invoice"
# 🎓 דיוור מערכת אישי (מסמך שהופק לך) — לארכיון, אבל לא לפח אחרי 48 שעות
AFEKA_KEEP_SUBJECT = r"הופק עבורך|מסמך"

# 📰 ניוזלטר של שולח מוכר (news.planetcinema, newsletter@bookaflight) — לא מקבל את קטגוריית השולח; Gmail/AI מחליטים
NEWSLETTER_SENDER = r"^(news|newsletter|marketing|promo)"

# 🧾 שולח קבלות מוכר נחשב "חשבון" רק אם הנושא באמת נראה כמו קבלה; אחרת ה-AI מחליט (Wolt שולחים גם פרסומות)
# "הזמנה/order" בכוונה לא כאן — אישור הזמנה שייך ל"הזמנות", לא ל"חשבונות"
RECEIPT_SUBJECT = r"קבל|חשבונ|חשבון|תשלום|חיוב|רכישה|עסק|₪|receipt|invoice|payment|refund|statement|paid|balance"

# ⏳ "אדם": כתובת של ספק מייל פרטי, או כתובת אישית בסגנון first.last / first_last — ולא מערכת או תשובה אוטומטית
PERSONAL_DOMAINS = ["gmail.com", "walla.co.il", "walla.com", "hotmail.com", "outlook.com", "yahoo.com", "icloud.com"]
NOT_PERSON = r"reply|notif|news|service|support|system|mailer|alert|security|billing|invoice|marketing|bounce"
AUTO_REPLY_SUBJECT = r"מענה אוטומטי|auto.?reply|automatic reply|out of office"

# 🛡️ לא נמחקים לעולם, גם אם ה-AI חושב שזה זבל
PROTECT = [
    "afeka.ac.il", "gov.il", "maccabi4u.org.il", "che.org.il",
    "max-finance.co.il", "isracard.co.il", "cal-online.co.il", "leumi.co.il", "bankhapoalim.co.il",
    "discountbank.co.il", "mizrahi-tefahot.co.il",
    "meiavivim.co.il", "milgam.co.il", "amisragas.co.il",
    "openai.com", "anthropic.com",  # 27.12: Wolt, 10bis, Google, GitHub, Vercel כבר לא מוגנים מפרסומת/זבל (המפרט)
    "gmail.com",                 # אנשים פרטיים
]
PROTECT_SUBJECT = (
    r"security|sign.?in|password|verif|login|new device|"
    r"אבטח|סיסמ|אימות|התחברות|כניסה|חשבונית|קבלה|חשבון|תשלום|invoice|receipt"
)

# 🏷️ שולחים מוכרים — הקטגוריה נקבעת בלי AI (חוסך טוקנים). כתובת מדויקת גוברת על דומיין.
KNOWN = {
    "docs": ["harel-group.co.il", "clal-ins.co.il", "meitav.co.il", "migdal.co.il", "fnx.co.il", "menoramivt.co.il",
             "altshul.co.il"],  # 📄 דוחות פנסיה, גמל וביטוח — לארכיון, לא "חשוב"
    "notice": ["notice@info.aliexpress.com"],  # "יש לך הודעות ממוכרים"
    "important": ["gov.il", "maccabi4u.org.il", "che.org.il", "gmail.com"],  # gmail.com = אנשים פרטיים
    "studies": ["afeka.ac.il"],
    "bill": ["meiavivim.co.il", "milgam.co.il", "amisragas.co.il", "max-finance.co.il", "10bis.co.il",
             "wolt.com", "googleplay-noreply@google.com", "invoice@mail.anthropic.com",
             "payme.io", "splitwise.com", "paypal.com", "pango.co.il", "printernet.co.il"],
    "dev": ["github.com", "vercel.com", "replit.com", "supabase.com", "supabase.io", "render.com"],
    "orders": ["bookaflight.co.il", "israir.co.il", "elal-airlines.com", "elal.co.il", "gett.com",
               "autotel.co.il", "planetcinema.co.il"],
}

# 🏛️ שולח "חשוב" שה-AI מחליט עליו: חשוב או 📄 מסמכים (רק עדכון). "כללי" עדיין עולה ל"חשוב"
ASK_AI = []  # 27.12: gov.il תמיד 📬 ובתיבה (השומר), בלי AI
# 🔔 התראת שירות לפח אחרי יומיים גם כשהשולח מוגן — רק שירותים, לא בנק / ממשלה / אנשים
SERVICES = ["github.com", "vercel.com", "openai.com", "anthropic.com", "google.com", "10bis.co.il", "wolt.com"]

# 🧾 משלמים מראש / בחיוב אוטומטי: "חשבונית" מהם היא קבלה, לא חשבון לתשלום (6.12: דומינו'ס ופנגו נשארו "פתוחים")
AUTO_PAID = ["dominos.co.il", "pango.co.il", "moovit-pango.co.il", "wolt.com", "10bis.co.il", "gett.com", "autotel.co.il"]  # לא iCount: גם "חשבונית עסקה" לתשלום יוצאת משם

# 💳 קישור תשלום מוצג רק אם הוא באתר של השולח עצמו או של סולק מוכר
PAYMENT_PROCESSORS = ["tranzila.com", "cardcom.solutions", "meshulam.co.il", "payplus.co.il",
                      "icredit.co.il", "pelecard.biz", "gov.il"]

# 💸 הוצאות עסק → monday ("💼 עסקים ופרויקטים" → "💰 הכנסות והוצאות"). דומיין → (ספק, מה, פרויקט או None)
BUSINESS_VENDORS = {
    "openai.com": ("OpenAI", "טעינת קרדיט API", "🤖 בוטים בטלגרם (יוסי, חדשות)"),
    "anthropic.com": ("Anthropic", "מנוי Claude", None),
    "vercel.com": ("Vercel", "חיוב חודשי", "🎯 AMIRNET"),
    "supabase.com": ("Supabase", "חיוב חודשי", "🎯 AMIRNET"),
    "supabase.io": ("Supabase", "חיוב חודשי", "🎯 AMIRNET"),
    "render.com": ("Render", "חיוב חודשי", "🛒 בוט עלי אקספרס"),
    "namecheap.com": ("Namecheap", "דומיין", None),
    "godaddy.com": ("GoDaddy", "דומיין", None),
    "porkbun.com": ("Porkbun", "דומיין", None),
    "cloudflare.com": ("Cloudflare", "דומיין", None),
}
# קבלה אמיתית — לא "נשארו לך $3", לא "החיוב נכשל", לא "יחויב בעוד שבוע"
EXPENSE_SUBJECT = r"receipt|invoice|funded|payment|paid|קבלה|חשבונית"
NOT_EXPENSE_SUBJECT = r"remaining|failed|declined|upcoming|will be charged|trial|reminder|past due"
USD_TO_ILS = 3.4  # ברירת מחדל בלבד: כל ריצה מחליפה בשער היציג של בנק ישראל (sync_script.usd_rate); הסכום בדולרים נשמר בהערות

# 🏠 Splitwise (קבוצת הדירה): מי הוסיף את ההוצאה → למי משלמים
SPLITWISE_PAYEES = {"Maxim": "מקסים"}

# 🛒 אישור הזמנה בחנות אונליין (15.11: אמזון "Ordered 3 items: ..." נכנס ל-✈️ ולא הגיע לבוט הכספים).
# רק לפי הנושא: בגוף של אמזון יש תמיד "Shipped / Out for delivery / Delivered" (פס ההתקדמות)
ORDER_SUBJECT = (r"\bordered\b|order confirm|order received|your order|thanks for your order|thank you for your order|"
                 r"אישור הזמנה|הזמנתך|ההזמנה שלך|הזמנה מס|הזמנה התקבלה|הזמנה חדשה")
# משלוח/ביטול/החזר — אותה הזמנה, לא רכישה נוספת; טיסות והזמנות מקום — נשארות ב-✈️ בלי הצעה
NOT_ORDER_SUBJECT = (r"ship|deliver|arriv|dispatch|on the way|out for|cancel|refund|return|review|rate |feedback|"
                     r"flight|booking|hotel|reservation|נשלח|נמסר|בדרך|משלוח|בוטל|ביטול|החזר|דרג|חוות דעת|טיסה|מלון|כרטיס")
ORDER_NUMBER = r"(?:order\s*(?:#|number|no\.?)|הזמנה\s*(?:מס['׳]?|#|מספר))\s*:?\s*([A-Z0-9][A-Z0-9-]{4,})"

# 🛡️ השומר (27.12, המפרט): לא נזרקים לעולם, נבדק לפני כל כלל אחר
AFEKA_URGENT = r"ציון|ציונים|מלגה|הצטיינות|בחינה|בחינות|מועד ב|ערעור|דחיה|דחייה|החזר חד פעמי|שיעור השלמה|מבוטל|ביטול שיעור"
SHIPPING = ["postil.co.il", "postil.com", "israelpost.co.il", "bar-ltd.co.il", "shipment-tracking@amazon.com",
            "transaction@notice.aliexpress.com", "cainiao.com"]
# מספר מעקב: RS0018793613Q, GH001495107, PH8004499707, GWD005221746 (אותיות גדולות בלבד; מספר הזמנה של עלי הוא ספרות בלבד)
TRACKING_NUMBER = r"(?<![A-Za-z0-9])[A-Z]{2,3}\d{8,14}[A-Z]{0,2}(?![A-Za-z0-9])"
# משלוח שדורש פעולה (איסוף, תשלום, מכס, אישור) — נשאר בתיבה
SHIP_ACTION = (r"איסוף|לאסוף|לתשלום|לשלם|תשלום|עלויות|מכס|נדרש|אישור|"
               r"pickup|pick up|collect|customs|payment|action required|"
               r"בעיה|עיכוב|עוכב|הוחזר|החזרה לשולח|נכשל|failed|delay|exception|returned")  # 1.1.27: גם בעיה במשלוח
SHIP_STATUS = (r"נאספ\w*|נשלח\w*|בדרך|הגיע\w*|במדינה|נמסר\w*|לאיסוף|ממתינ\w*|"
               r"shipped|in transit|arrived|out for delivery|delivered|ready for pickup")

# 🔐 התראות אבטחה של Google/Microsoft → לפח, חוץ מחריגה אמיתית (לפי הנושא, בלי AI)
SECURITY_SENDERS = ["google.com", "microsoft.com", "microsoftonline.com"]
SECURITY_ANOMALY = (r"suspicious|unusual|blocked|critical|someone (?:has|tried|may)|"
                    r"ניסיון|חשוד|חשודה|חריג|חריגה|נחסם|נחסמה|לא שגרתי\w*|לא מוכר\w*|unrecognized")
# 💻 Vercel → לפח, חוץ מפריסה שנכשלה או כניסה חדשה
VERCEL_KEEP = r"fail|error|new login|sign.?in from|new sign.?in"

# 💰 1.1.27: ערך כספי או דדליין (קרדיט, זיכוי, גיפט קארד) — לא נזרק לעולם; 🎟️ קופונים בארכיון. בלי "קופון":
# כל פרסומת של AliExpress מציעה קופון
MONEY_VALUE = r"\$\d+\S* (?:in )?(?:\w+ )?credit|credit expires|קרדיט|זיכוי|gift ?card|גיפט ?קארד|redeem"  # לא refund / credit card: קבלה נשארת 🧾
# 📬 1.1.27: "ההזמנה תסומן כהושלמה" — החלון האחרון לפתוח מחלוקת; 📬 בארכיון (10 בבת אחת הציפו את התיבה)
ORDER_CLOSING = r"בהמתנה לאישור|תסומן בקרוב כהזמנה שהושלמה|will be marked as completed|confirm (?:receipt|delivery)"
# 🗑️ 1.1.27: בקשת ביקורת על הזמנה — לפח
REVIEW_REQUEST = r"איך הלך|כתבו ביקורת|לכתוב ביקורת|write a review|leave a review|rate your"
# 🔐 1.1.27: דיוור (List-Unsubscribe) מכתובת security@ בלי פנייה אישית הוא שיווק ("security checks to do")
PERSONAL_SECURITY = r"\byou|\byour|שלך|קוד|code|\d{4,}"
