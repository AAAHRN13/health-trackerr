import random
from datetime import datetime, time
from zoneinfo import ZoneInfo

import streamlit as st

st.set_page_config(page_title="Daily Health Tracker", page_icon="🌿", layout="wide")

s = st.session_state
s.setdefault("page", "menu")
s.setdefault("lang", "en")
s.setdefault("tip", random.randrange(5))
s.setdefault("data", {})          # القيم المحفوظة (تبقى عند التنقل بين الصفحات)
s.setdefault("reminders", False)


def t(en, ar):
    """يرجع النص حسب اللغة المختارة."""
    return ar if s.lang == "ar" else en


def go(page):
    s.page = page


TIPS = [
    ("Remember to drink water regularly throughout the day.", "تذكر شرب الماء بانتظام خلال اليوم."),
    ("Taking short movement breaks can help you stay active.", "أخذ فترات قصيرة للحركة يساعدك على البقاء نشيطًا."),
    ("A regular sleep schedule can support your daily routine.", "الالتزام بجدول نوم منتظم يساعد في تنظيم يومك."),
    ("Take breaks from screens during long study sessions.", "خذ استراحات من الشاشات أثناء الدراسة لفترات طويلة."),
    ("Enjoy a variety of nutritious foods every day.", "احرص على تناول أطعمة متنوعة ومغذية كل يوم."),
]

# التصميم
st.markdown("""
<style>
h1, h2, h3 { color: #174d3d; }
.stApp { background: #f5f8f6; color: #263b32; }
.stButton button { background: #174d3d; color: white; border-radius: 9px; }
</style>
""", unsafe_allow_html=True)
if s.lang == "ar":
    st.markdown("<style>.stMain { direction: rtl; text-align: right; }</style>",
                unsafe_allow_html=True)


def main_menu():
    st.header(t("🏠 Main menu", "🏠 القائمة الرئيسية"))
    st.write(t("Choose a section to get started.", "اختر القسم الذي تريد الدخول إليه."))
    items = [
        ("dashboard", "📊", t("Dashboard", "لوحة التحكم"), t("Track your daily health progress.", "تابع تقدمك الصحي اليومي.")),
        ("settings", "⚙️", t("Settings", "الإعدادات"), t("Manage language and reminders.", "تحكم في اللغة والتذكيرات.")),
        ("tips", "💡", t("Daily health tips", "النصائح الصحية اليومية"), t("Discover healthy daily tips.", "اكتشف نصائح صحية يومية.")),
        ("feedback", "💬", t("Feedback", "الملاحظات والاقتراحات"), t("Share your ideas and suggestions.", "شاركنا أفكارك واقتراحاتك.")),
    ]
    cols = st.columns(2)
    for i, (key, icon, title, desc) in enumerate(items):
        with cols[i % 2].container(border=True):
            st.subheader(f"{icon} {title}")
            st.write(desc)
            st.button(t("Open", "فتح"), key=f"open_{key}", on_click=go, args=(key,), use_container_width=True)


def dashboard():
    st.header(t("📊 Health dashboard", "📊 لوحة الصحة"))
    st.info(t(*TIPS[s.tip]))
    d = s.data
    left, right = st.columns(2)

    # الخطوات
    with left.container(border=True):
        st.subheader(t("👟 Daily steps", "👟 الخطوات اليومية"))
        value = st.number_input(t("Steps (goal: 10,000)", "الخطوات (الهدف: 10,000)"),
                                min_value=0, value=d.get("steps", 0), step=100)
        if st.button(t("Save steps", "حفظ الخطوات")):
            d["steps"] = value
        if "steps" in d:
            pct = min(d["steps"] / 10000, 1.0)
            st.progress(pct)
            st.write(f"{d['steps']:,} {t('steps', 'خطوة')} — {round(pct * 100)}%")
            left_steps = 10000 - d["steps"]
            if left_steps > 0:
                st.write(t(f"You need {left_steps:,} more steps to reach your goal!",
                           f"تحتاج إلى {left_steps:,} خطوة إضافية للوصول إلى هدفك!"))
            else:
                st.success(t("🎉 You reached your daily goal!", "🎉 أحسنت! وصلت إلى هدفك اليومي!"))

    # الماء
    with right.container(border=True):
        st.subheader(t("💧 Water intake", "💧 شرب الماء"))
        value = st.number_input(t("Cups (goal: 8)", "الأكواب (الهدف: 8)"),
                                min_value=0.0, value=d.get("water", 0.0), step=0.5)
        if st.button(t("Save water", "حفظ كمية الماء")):
            d["water"] = value
        if "water" in d:
            pct = min(d["water"] / 8, 1.0)
            st.progress(pct)
            st.write(f"{d['water']:g} {t('cups', 'أكواب')} — {round(pct * 100)}%")

    # وقت الشاشة
    with left.container(border=True):
        st.subheader(t("📱 Screen time", "📱 وقت الشاشة"))
        value = st.number_input(t("Hours today", "عدد الساعات اليوم"),
                                min_value=0.0, max_value=24.0, value=d.get("screen", 0.0), step=0.5)
        if st.button(t("Save screen time", "حفظ وقت الشاشة")):
            d["screen"] = value
        if "screen" in d:
            st.progress(d["screen"] / 24)
            st.write(f"{d['screen']:g} {t('hours recorded.', 'ساعة مسجلة.')}")

    # النوم
    with right.container(border=True):
        st.subheader(t("🌙 Sleep tracker", "🌙 متتبع النوم"))
        bed = st.time_input(t("Bedtime", "وقت النوم"), value=d.get("bed", time(22, 0)), step=60)
        wake = st.time_input(t("Wake-up time", "وقت الاستيقاظ"), value=d.get("wake", time(7, 0)), step=60)
        if st.button(t("Calculate sleep", "احسب مدة النوم")):
            if bed == wake:
                st.error(t("Choose two different times.", "اختر وقتين مختلفين."))
            else:
                d["bed"], d["wake"] = bed, wake
        if "bed" in d:
            minutes = ((d["wake"].hour * 60 + d["wake"].minute)
                       - (d["bed"].hour * 60 + d["bed"].minute)) % 1440
            h, m = divmod(minutes, 60)
            st.success(t(f"Your sleep duration is {h} hours and {m} minutes.",
                         f"مدة نومك هي {h} ساعات و {m} دقيقة."))

    st.subheader(t("🌱 Healthy challenge", "🌱 التحدي الصحي"))
    st.write(t("💧 Remember to take regular water breaks.", "💧 تذكر أخذ استراحات منتظمة لشرب الماء."))
    st.write(t("🚶 Take short movement breaks during the day.", "🚶 خذ فترات قصيرة للحركة خلال اليوم."))


def settings():
    st.header(t("⚙️ Settings", "⚙️ الإعدادات"))
    choice = st.radio(t("🌐 Language", "🌐 اللغة"), ["en", "ar"],
                      index=["en", "ar"].index(s.lang),
                      format_func=lambda x: {"en": "English", "ar": "العربية"}[x])
    if choice != s.lang:
        s.lang = choice
        st.rerun()
    s.reminders = st.toggle(t("🔔 Sleep reminders", "🔔 تذكيرات النوم"), value=s.reminders)
    st.caption(t("Save your sleep times first. Reminders show only while the app is open.",
                 "احفظ أوقات النوم أولًا. التذكيرات تظهر فقط والتطبيق مفتوح."))


def tips():
    st.header(t("💡 Daily health tips", "💡 النصائح الصحية اليومية"))
    if st.button(t("Show another tip", "اعرض نصيحة أخرى")):
        s.tip = random.choice([i for i in range(len(TIPS)) if i != s.tip])
    st.info(t(*TIPS[s.tip]))
    st.subheader(t("More healthy habits", "عادات صحية أخرى"))
    for en, ar in [
        ("💧 Drink water regularly during the day.", "💧 اشرب الماء بانتظام خلال اليوم."),
        ("🚶 Take breaks to move your body.", "🚶 خذ استراحات لتحريك جسمك."),
        ("🌙 Try to follow a regular sleep schedule.", "🌙 حاول الالتزام بجدول نوم منتظم."),
        ("📱 Take breaks from screens.", "📱 خذ استراحات من الشاشات."),
    ]:
        st.write(t(en, ar))


def feedback():
    st.header(t("💬 Feedback", "💬 الملاحظات والاقتراحات"))
    with st.form("feedback_form", clear_on_submit=True):
        st.text_input(t("Your name (optional)", "اسمك (اختياري)"))
        text = st.text_area(t("Your feedback", "ملاحظاتك"))
        sent = st.form_submit_button(t("Submit feedback", "إرسال الملاحظات"))
    if sent:
        if text.strip():
            st.success(t("Thank you for your feedback!", "شكرًا على ملاحظاتك!"))
        else:
            st.warning(t("Please write your feedback first.", "يرجى كتابة ملاحظاتك أولًا."))
    st.caption(t("Demo only: feedback is not stored.", "نسخة تجريبية: الملاحظات لا تُحفظ."))


@st.fragment(run_every="30s")
def check_reminders():
    """يفحص الوقت كل 30 ثانية ويعرض تذكيرًا."""
    if not s.reminders or "bed" not in s.data:
        return
    now = datetime.now(ZoneInfo(st.context.timezone or "Asia/Bahrain"))
    for key, msg in [("bed", t("It is your bedtime!", "حان وقت النوم!")),
                     ("wake", t("Good morning! Time to wake up.", "صباح الخير! حان وقت الاستيقاظ."))]:
        target = s.data[key]
        stamp = f"{key}-{now.date()}-{target}"
        if (now.hour, now.minute) == (target.hour, target.minute) and s.get("last_" + key) != stamp:
            s["last_" + key] = stamp
            st.toast(msg, icon="🔔")


st.title("🌿 Daily Health Tracker")
st.caption(t("Your daily healthy habits in one place.", "عاداتك الصحية اليومية في مكان واحد."))
if s.page != "menu":
    st.button(t("Main menu", "القائمة الرئيسية"), on_click=go, args=("menu",))

{"menu": main_menu, "dashboard": dashboard, "settings": settings,
 "tips": tips, "feedback": feedback}[s.page]()
check_reminders()
