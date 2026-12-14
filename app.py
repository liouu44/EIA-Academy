import streamlit as st
import pandas as pd
import plotly.express as px
import os
import base64
from datetime import datetime
from io import BytesIO
from data_manager import load_data, save_new_student, COLUMNS
from statistical_analysis import render_statistical_analysis

# ==========================================
# 1. إعداد الصفحة
# ==========================================

st.set_page_config(
    page_title="EIA Academy | الأكاديمية المصرية للإدارة والمحاسبة",
    page_icon="eia_logo.png" if os.path.exists("eia_logo.png") else "🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. الألوان والتصميم (هوية EIA المستوحاة من الشعار)
# ==========================================

NAVY = "#17365D"
BLUE = "#2878C8"
SKY = "#65B9E8"
LIGHT = "#F3F8FF"
WHITE = "#FFFFFF"
COPPER = "#C58B50"


def get_base64_image(image_path):
    """تحويل الشعار إلى Base64 لعرضه داخل إطارات HTML/CSS بدقة"""
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return None


LOGO_BASE64 = get_base64_image("eia_logo.png")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Cairo', sans-serif !important;
    direction: rtl;
}

.stApp {
    background-color: #F3F8FF;
}

.main .block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1380px;
}

h1, h2, h3, h4, h5, h6, p, label, .stMarkdown, .stCaption {
    text-align: right;
    font-family: 'Cairo', sans-serif !important;
}

h1, h2, h3 {
    color: #17365D;
    font-weight: 800;
}

div[data-baseweb="input"],
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"] {
    direction: rtl !important;
    text-align: right !important;
    border-radius: 10px !important;
    border-color: #CBDDF2 !important;
    background-color: #FFFFFF !important;
}

div[data-baseweb="input"] input {
    text-align: right !important;
    font-family: 'Cairo', sans-serif !important;
}

div[data-baseweb="select"] span {
    text-align: right !important;
    font-family: 'Cairo', sans-serif !important;
}

/* القائمة الجانبية */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #17365D 0%, #0E233E 100%);
    border-left: 3px solid #C58B50;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
    font-family: 'Cairo', sans-serif !important;
}

.sidebar-logo-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 12px 10px 8px 10px;
    text-align: center;
}

.sidebar-logo-circle {
    width: 118px;
    height: 118px;
    border-radius: 50%;
    background: #FFFFFF;
    padding: 5px;
    border: 3px solid #C58B50;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.28);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
}

.sidebar-logo-circle img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    border-radius: 50%;
}

section[data-testid="stSidebar"] .stRadio > div {
    gap: 8px;
}

section[data-testid="stSidebar"] .stRadio label {
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    padding: 11px 14px;
    margin-bottom: 4px;
    transition: all 0.25s ease;
    cursor: pointer;
    width: 100%;
}

section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(197, 139, 80, 0.22);
    border-color: #C58B50;
    transform: translateX(-3px);
}

/* البانر الرئيسي */
.eia-hero {
    background: linear-gradient(135deg, #17365D 0%, #1F4E88 55%, #2878C8 100%);
    padding: 32px 36px;
    border-radius: 22px;
    color: #FFFFFF;
    margin-bottom: 24px;
    border-bottom: 4px solid #C58B50;
    box-shadow: 0 10px 28px rgba(23, 54, 93, 0.14);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    flex-wrap: wrap;
}

.eia-hero-text {
    flex: 1;
    min-width: 260px;
}

.eia-hero-badge {
    display: inline-block;
    background: rgba(197, 139, 80, 0.22);
    border: 1px solid #C58B50;
    color: #FFE4C4;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 12px;
}

.eia-hero h1 {
    color: #FFFFFF !important;
    font-size: 32px;
    font-weight: 900;
    margin: 0 0 10px 0;
    line-height: 1.3;
}

.eia-hero p {
    color: #EAF6FF !important;
    font-size: 15.5px;
    margin: 0;
    line-height: 1.7;
}

.eia-hero-logo {
    width: 125px;
    height: 125px;
    border-radius: 50%;
    background: #FFFFFF;
    padding: 6px;
    border: 3px solid #C58B50;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
    flex-shrink: 0;
}

.eia-hero-logo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    border-radius: 50%;
}

/* بطاقات المؤشرات */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-top: 4px solid #2878C8;
    padding: 18px 20px;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(23, 54, 93, 0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(23, 54, 93, 0.09);
    border-top-color: #C58B50;
}

div[data-testid="stMetricLabel"] {
    color: #5A738E !important;
    font-weight: 700 !important;
    font-size: 14px !important;
}

div[data-testid="stMetricValue"] {
    color: #17365D !important;
    font-weight: 900 !important;
    font-size: 28px !important;
}

/* بطاقات المجالات والكورسات */
.track-card {
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-right: 5px solid #17365D;
    border-radius: 16px;
    padding: 20px 22px;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(23, 54, 93, 0.04);
    transition: all 0.25s ease;
}

.track-card:hover {
    transform: translateY(-3px);
    border-right-color: #C58B50;
    box-shadow: 0 8px 22px rgba(23, 54, 93, 0.09);
}

.track-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
}

.track-card h4 {
    color: #17365D;
    font-size: 18px;
    font-weight: 800;
    margin: 0;
}

.track-badge {
    background: #F3F8FF;
    color: #2878C8;
    border: 1px solid #CBE0F5;
    padding: 3px 11px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 700;
}

.track-card p {
    color: #5B728A;
    font-size: 13.5px;
    margin: 0;
    line-height: 1.6;
}

.course-card {
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-top: 3px solid #65B9E8;
    border-radius: 15px;
    padding: 18px;
    min-height: 122px;
    margin-bottom: 14px;
    box-shadow: 0 3px 12px rgba(23, 54, 93, 0.04);
    transition: all 0.25s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.course-card:hover {
    transform: translateY(-3px);
    border-top-color: #C58B50;
    box-shadow: 0 8px 20px rgba(23, 54, 93, 0.09);
}

.course-card h4 {
    color: #17365D;
    font-size: 15.5px;
    font-weight: 800;
    margin: 0 0 10px 0;
    line-height: 1.45;
}

.course-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-top: 1px dashed #E2EEF9;
    padding-top: 8px;
    margin-top: auto;
}

.course-tag {
    font-size: 11.5px;
    color: #2878C8;
    font-weight: 700;
}

.course-academy {
    font-size: 11px;
    color: #C58B50;
    font-weight: 700;
}

/* التبويبات */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #FFFFFF;
    padding: 8px;
    border-radius: 14px;
    border: 1px solid #DCEAF7;
    flex-wrap: wrap;
}

.stTabs [data-baseweb="tab"] {
    height: 42px;
    border-radius: 10px;
    padding: 0 18px;
    font-weight: 700;
    color: #17365D;
    font-family: 'Cairo', sans-serif !important;
}

.stTabs [aria-selected="true"] {
    background-color: #17365D !important;
    color: #FFFFFF !important;
}

/* الأزرار والحاويات */
.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #2878C8 0%, #17365D 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 11px !important;
    min-height: 46px !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    font-family: 'Cairo', sans-serif !important;
    box-shadow: 0 4px 12px rgba(40, 120, 200, 0.22) !important;
    transition: all 0.25s ease !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(135deg, #17365D 0%, #C58B50 100%) !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(23, 54, 93, 0.28) !important;
}

.section-card {
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-top: 4px solid #17365D;
    border-radius: 18px;
    padding: 22px 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 16px rgba(23, 54, 93, 0.05);
}

.stat-model-card {
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-right: 5px solid #2878C8;
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 16px;
    box-shadow: 0 4px 14px rgba(23, 54, 93, 0.04);
}

.stat-explain-box {
    background: #F8FBFF;
    border: 1px solid #D5E6F7;
    border-right: 4px solid #C58B50;
    border-radius: 12px;
    padding: 14px 18px;
    margin-top: 10px;
    margin-bottom: 12px;
    color: #1F3854;
    font-size: 14px;
    line-height: 1.75;
}

.section-header-title {
    color: #17365D;
    font-size: 18px;
    font-weight: 800;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.section-header-sub {
    color: #6B8299;
    font-size: 13px;
    margin-bottom: 6px;
}

.receipt-card {
    background: #FFFFFF;
    border: 1px solid #C58B50;
    border-right: 6px solid #17365D;
    border-radius: 16px;
    padding: 20px 24px;
    margin-top: 16px;
    box-shadow: 0 4px 16px rgba(23, 54, 93, 0.06);
}

.receipt-card h4 {
    color: #17365D;
    margin: 0 0 12px 0;
    font-size: 17px;
}

.receipt-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 10px;
    font-size: 14px;
    color: #2C435B;
}

hr {
    border-color: #DCEAF7;
    margin: 1.5rem 0;
}

@media (max-width: 768px) {
    .eia-hero {
        padding: 22px 20px;
        text-align: center;
        justify-content: center;
    }
    .eia-hero h1 {
        font-size: 24px;
        text-align: center;
    }
    .eia-hero p {
        font-size: 14px;
        text-align: center;
    }
    .eia-hero-logo {
        width: 95px;
        height: 95px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. إعدادات المشروع
# ==========================================

LOGO_FILE = "eia_logo.png"
try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "1234")

# ==========================================
# 4. مجالات وكورسات التدريب
# ==========================================

COURSES = {

    "المحاسبة والمالية": [
        "المحاسبة المالية",
        "المحاسبة الإلكترونية",
        "المحاسبة الضريبية",
        "التحليل المالي وإعداد الموازنات",
        "المراجعة والتدقيق المالي"
    ],

    "الإدارة والموارد البشرية": [
        "إدارة الموارد البشرية HR",
        "التوظيف واختيار الكفاءات",
        "إدارة المشروعات",
        "إدارة الأعمال",
        "التسويق الرقمي"
    ],

    "تحليل البيانات والتكنولوجيا": [
        "تحليل البيانات Data Analysis",
        "ذكاء الأعمال Power BI",
        "تحليل البيانات باستخدام Excel",
        "قواعد البيانات SQL",
        "الذكاء الاصطناعي وتطبيقاته"
    ],

    "البرمجة والأمن السيبراني": [
        "أساسيات البرمجة Python",
        "تطوير مواقع الويب",
        "الأمن السيبراني Cybersecurity",
        "أمن الشبكات",
        "اختبار الاختراق الأخلاقي"
    ]

}

ALL_COURSES = [
    course
    for group in COURSES.values()
    for course in group
]


LEVELS = [
    "الفرقة الأولى",
    "الفرقة الثانية",
    "الفرقة الثالثة",
    "الفرقة الرابعة",
    "خريج"
]


DEPARTMENTS = [
    "نظم ومعلومات",
    "محاسبة",
    "إدارة أعمال",
    "اقتصاد",
    "أخرى"
]


# تحميل البيانات (أونلاين من Google Sheets أو محلياً من Excel)
df, storage_mode = load_data()


# ==========================================
# 5. القائمة الجانبية
# ==========================================

with st.sidebar:

    if LOGO_BASE64:
        st.markdown(f"""
        <div class="sidebar-logo-wrapper">
            <div class="sidebar-logo-circle">
                <img src="data:image/png;base64,{LOGO_BASE64}" alt="EIA Logo">
            </div>
            <h2 style="color:white; font-size:26px; font-weight:900; margin:0; text-align:center;">
                EIA Academy
            </h2>
            <p style="color:#FFE4C4; font-size:12px; font-weight:700; margin:2px 0 4px 0; text-align:center;">
                الأكاديمية المصرية للإدارة والمحاسبة
            </p>
            <p style="color:#BBDCF5; font-size:11px; margin:0; text-align:center;">
                منصة التدريب والتطوير المهني
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding:10px 0 15px;">
            <h1 style="color:white; font-size:32px; margin:0; text-align:center;">EIA Academy</h1>
            <p style="color:#FFE4C4; font-size:13px; text-align:center;">الأكاديمية المصرية للإدارة والمحاسبة</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "التنقل في المنصة",
        [
            "🏠 الرئيسية",
            "📝 تسجيل طالب",
            "📊 لوحة الإدارة"
        ]
    )

    st.divider()

    st.markdown("""
    <div style="text-align:center; font-size:11px; color:#A8C6E5; padding-top:4px;">
        وزارة التعليم العالي<br>
        معهد الإسكندرية للإدارة والمحاسبة
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 6. الصفحة الرئيسية
# ==========================================

if page == "🏠 الرئيسية":

    logo_hero_html = (
        f'<div class="eia-hero-logo"><img src="data:image/png;base64,{LOGO_BASE64}" alt="EIA Logo"></div>'
        if LOGO_BASE64 else ""
    )

    st.markdown(f"""
    <div class="eia-hero">
        <div class="eia-hero-text">
            <span class="eia-hero-badge">✦ الأكاديمية المصرية للإدارة والمحاسبة</span>
            <h1>مرحباً بك في منصة EIA Academy</h1>
            <p>
                بوابتك الأكاديمية والمهنية للتدريب المتخصص في المحاسبة، الإدارة،
                تحليل البيانات، والبرمجة. اكتشف البرامج التدريبية المعتمدة وسجّل الآن
                لبناء مسارك المهني.
            </p>
        </div>
        {logo_hero_html}
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("مجالات التدريب", len(COURSES))

    with c2:
        st.metric("البرامج التدريبية", len(ALL_COURSES))

    with c3:
        st.metric("إجمالي المسجلين", len(df))

    with c4:
        graduates = (
            int((df["المرحلة الدراسية"] == "خريج").sum())
            if len(df) else 0
        )
        st.metric("عدد الخريجين", graduates)

    st.divider()

    st.subheader("مجالات التدريب الرئيسية")
    st.caption("اختر المجال المناسب لتخصصك الأكاديمي أو طموحك المهني")

    categories = list(COURSES.keys())

    icons = ["💼", "👥", "📊", "💻"]

    descriptions = [
        "برامج متخصصة في المحاسبة المالية والإلكترونية والضريبية والتحليل المالي والمراجعة.",
        "برامج متكاملة في إدارة الموارد البشرية، التوظيف، إدارة المشروعات، والتسويق الرقمي.",
        "مسارات تطبيقية في تحليل البيانات، ذكاء الأعمال Power BI، قواعد البيانات، والذكاء الاصطناعي.",
        "برامج تقنية متقدمة في البرمجة بلغة Python، تطوير الويب، الأمن السيبراني، وأمن الشبكات."
    ]

    cols = st.columns(2)

    for index, category in enumerate(categories):
        with cols[index % 2]:
            st.markdown(
                f"""
                <div class="track-card">
                    <div class="track-card-header">
                        <h4>{icons[index]} {category}</h4>
                        <span class="track-badge">{len(COURSES[category])} برامج تدريبية</span>
                    </div>
                    <p>{descriptions[index]}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    st.subheader("دليل البرامج التدريبية المتاحة")
    st.caption("تصفح البرامج حسب المجال التدريبي")

    tab_names = ["جميع البرامج (20)"] + categories
    tabs = st.tabs(tab_names)

    with tabs[0]:
        cols = st.columns(3)
        idx_counter = 0
        for cat_name, cat_courses in COURSES.items():
            for course in cat_courses:
                with cols[idx_counter % 3]:
                    st.markdown(
                        f"""
                        <div class="course-card">
                            <h4>✦ {course}</h4>
                            <div class="course-meta">
                                <span class="course-tag">{cat_name}</span>
                                <span class="course-academy">EIA Academy</span>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                idx_counter += 1

    for i, cat_name in enumerate(categories, start=1):
        with tabs[i]:
            cols = st.columns(3)
            for index, course in enumerate(COURSES[cat_name]):
                with cols[index % 3]:
                    st.markdown(
                        f"""
                        <div class="course-card">
                            <h4>✦ {course}</h4>
                            <div class="course-meta">
                                <span class="course-tag">{cat_name}</span>
                                <span class="course-academy">EIA Academy</span>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    st.divider()

    st.info(
        "💡 للالتحاق بأي من البرامج التدريبية أعلاه، انتقل إلى صفحة «📝 تسجيل طالب» من القائمة الجانبية."
    )


# ==========================================
# 7. تسجيل طالب جديد
# ==========================================

elif page == "📝 تسجيل طالب":

    st.title("تسجيل طالب أو خريج جديد")
    st.caption("EIA Academy | استمارة الالتحاق بالبرامج التدريبية")

    st.markdown("""
    <div class="section-card">
        <div class="section-header-title">👤 أولاً: البيانات الشخصية</div>
        <div class="section-header-sub">يرجى كتابة الاسم الثلاثي أو الرباعي ورقم هاتف صحيح للتواصل</div>
    </div>
    """, unsafe_allow_html=True)

    name = st.text_input(
        "الاسم بالكامل *",
        placeholder="مثال: أحمد محمد محمود",
        key="student_name"
    )

    col1, col2 = st.columns(2)

    with col1:
        email = st.text_input(
            "البريد الإلكتروني *",
            placeholder="example@domain.com",
            key="student_email"
        )

    with col2:
        phone = st.text_input(
            "رقم الهاتف (11 رقماً) *",
            placeholder="01XXXXXXXXX",
            max_chars=11,
            key="student_phone"
        )

    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input(
            "العمر *",
            min_value=15,
            max_value=70,
            value=20,
            key="student_age"
        )

    with col2:
        department = st.selectbox(
            "القسم الدراسي *",
            DEPARTMENTS,
            key="student_department"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="section-card">
        <div class="section-header-title">🎓 ثانياً: البيانات الأكاديمية والبرنامج التدريبي</div>
        <div class="section-header-sub">اختر مرحلتك الدراسية (أو خريج)، ثم حدد مجال التدريب لعرض البرامج المتاحة به</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        level = st.selectbox(
            "المرحلة الدراسية *",
            LEVELS,
            key="student_level"
        )

    with col2:
        category = st.selectbox(
            "مجال التدريب *",
            list(COURSES.keys()),
            key="student_category"
        )

    course = st.selectbox(
        "البرنامج التدريبي المطلوب *",
        COURSES[category],
        key="student_course"
    )

    st.divider()

    submitted = st.button(
        "✔ تأكيد وإرسال طلب التسجيل",
        use_container_width=True
    )

    if submitted:

        clean_name = name.strip()
        clean_email = email.strip().lower()
        clean_phone = phone.strip()

        if (
            not clean_name
            or not clean_email
            or not clean_phone
        ):
            st.error("⚠️ من فضلك أكمل جميع البيانات المطلوبة (الاسم، البريد الإلكتروني، رقم الهاتف).")

        elif (
            "@" not in clean_email
            or "." not in clean_email.split("@")[-1]
        ):
            st.error("⚠️ صيغة البريد الإلكتروني غير صحيحة.")

        elif (
            not clean_phone.isdigit()
            or len(clean_phone) != 11
        ):
            st.error("⚠️ رقم الهاتف يجب أن يتكون من 11 رقماً باللغة الإنجليزية (مثال: 01012345678).")

        elif (
            clean_email
            in df["البريد الإلكتروني"]
            .astype(str)
            .str.strip()
            .str.lower()
            .values
        ):
            st.warning("⚠️ هذا البريد الإلكتروني مسجل بالفعل في قاعدة البيانات.")

        else:
            reg_time = datetime.now().strftime("%Y-%m-%d %H:%M")

            new_student = {
                "الاسم": clean_name,
                "البريد الإلكتروني": clean_email,
                "رقم الهاتف": clean_phone,
                "العمر": age,
                "القسم": department,
                "المرحلة الدراسية": level,
                "مجال التدريب": category,
                "الدورة": course,
                "تاريخ التسجيل": reg_time
            }

            df, saved_mode = save_new_student(new_student, df)

            st.success("🎉 تم تسجيل بياناتك بنجاح في EIA Academy!")

            st.markdown(f"""
            <div class="receipt-card">
                <h4>📋 ملخص إيصال التسجيل</h4>
                <div class="receipt-grid">
                    <div><strong>الاسم:</strong> {clean_name}</div>
                    <div><strong>القسم:</strong> {department}</div>
                    <div><strong>المرحلة:</strong> {level}</div>
                    <div><strong>مجال التدريب:</strong> {category}</div>
                    <div><strong>البرنامج:</strong> {course}</div>
                    <div><strong>تاريخ التسجيل:</strong> {reg_time}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.balloons()


# ==========================================
# 8. لوحة الإدارة + استدعاء وحدة التحليل الإحصائي
# ==========================================

elif page == "📊 لوحة الإدارة":

    st.title("لوحة تحكم الإدارة")
    st.caption("EIA Academy | متابعة التسجيلات والتحليل الإحصائي والنماذج التنبؤية")

    if "admin_logged" not in st.session_state:
        st.session_state.admin_logged = False

    if not st.session_state.admin_logged:

        col_empty1, col_login, col_empty2 = st.columns([1, 2, 1])

        with col_login:
            st.markdown("""
            <div class="section-card">
                <div class="section-header-title">🔐 تسجيل دخول الإدارة</div>
                <div class="section-header-sub">هذه الصفحة مخصصة لإدارة الأكاديمية فقط</div>
            </div>
            """, unsafe_allow_html=True)

            password = st.text_input(
                "كلمة مرور الإدارة",
                type="password",
                placeholder="أدخل كلمة المرور..."
            )

            if st.button("دخول لوحة الإدارة", use_container_width=True):
                if password == ADMIN_PASSWORD:
                    st.session_state.admin_logged = True
                    st.rerun()
                else:
                    st.error("كلمة المرور غير صحيحة.")

    else:

        top1, top2 = st.columns([4, 1])

        with top1:
            if storage_mode == "online":
                st.success("🟢 متصل بقاعدة البيانات السحابية (Google Sheets Online)")
            else:
                st.info("🟡 يعمل حالياً على التخزين المحلي (registrations.xlsx)")

        with top2:
            if st.button("تسجيل الخروج", use_container_width=True):
                st.session_state.admin_logged = False
                st.rerun()

        df, storage_mode = load_data()

        admin_tab1, admin_tab2 = st.tabs([
            "📊 المتابعة والتقارير الإدارية",
            "🔬 التحليل الإحصائي والنماذج (Statistical Analysis)"
        ])

        chart_colors = [NAVY, BLUE, SKY, COPPER, "#4B9CE2", "#8BBDE5"]

        common_layout = dict(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font=dict(family="Cairo, sans-serif", color=NAVY),
            title_font=dict(family="Cairo, sans-serif", size=16, color=NAVY)
        )

        with admin_tab1:

            st.subheader("المؤشرات الرئيسية (KPIs)")

            c1, c2, c3, c4 = st.columns(4)

            with c1:
                st.metric("إجمالي المسجلين", len(df))

            with c2:
                st.metric(
                    "البرامج المطلوبة",
                    df["الدورة"].nunique() if len(df) else 0
                )

            with c3:
                st.metric(
                    "متوسط الأعمار",
                    round(pd.to_numeric(df["العمر"], errors="coerce").mean(), 1) if len(df) else 0
                )

            with c4:
                graduates = (
                    int((df["المرحلة الدراسية"] == "خريج").sum())
                    if len(df) else 0
                )
                st.metric("عدد الخريجين", graduates)

            st.divider()

            if len(df) > 0:

                st.subheader("1. عدد التسجيلات حسب البرنامج التدريبي")

                course_counts = df["الدورة"].value_counts().reset_index()
                course_counts.columns = ["الدورة", "عدد الطلاب"]

                fig1 = px.bar(
                    course_counts,
                    x="الدورة",
                    y="عدد الطلاب",
                    color="عدد الطلاب",
                    color_continuous_scale=["#65B9E8", "#2878C8", "#17365D"],
                    text_auto=True
                )

                fig1.update_layout(
                    **common_layout,
                    xaxis_title="البرنامج التدريبي",
                    yaxis_title="عدد المسجلين",
                    coloraxis_showscale=False
                )

                st.plotly_chart(fig1, use_container_width=True)

                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("2. توزيع المسجلين حسب القسم الدراسي")

                    fig2 = px.pie(
                        df,
                        names="القسم",
                        hole=0.5,
                        color_discrete_sequence=chart_colors
                    )
                    fig2.update_layout(**common_layout)
                    fig2.update_traces(textposition="inside", textinfo="percent+label")

                    st.plotly_chart(fig2, use_container_width=True)

                with col2:
                    st.subheader("3. توزيع الأعمار")

                    fig3 = px.histogram(
                        df,
                        x="العمر",
                        nbins=10,
                        color_discrete_sequence=[BLUE],
                        text_auto=True
                    )
                    fig3.update_layout(
                        **common_layout,
                        xaxis_title="العمر",
                        yaxis_title="عدد المسجلين",
                        bargap=0.15
                    )

                    st.plotly_chart(fig3, use_container_width=True)

                st.divider()

                st.subheader("4. توزيع التسجيلات حسب مجال التدريب")

                category_counts = df["مجال التدريب"].value_counts().reset_index()
                category_counts.columns = ["مجال التدريب", "عدد الطلاب"]

                fig4 = px.pie(
                    category_counts,
                    names="مجال التدريب",
                    values="عدد الطلاب",
                    hole=0.45,
                    color_discrete_sequence=chart_colors
                )
                fig4.update_layout(**common_layout)
                fig4.update_traces(textposition="inside", textinfo="percent+label")

                st.plotly_chart(fig4, use_container_width=True)

                st.divider()

                st.subheader("سجل الطلاب والخريجين المسجلين")

                search = st.text_input(
                    "🔍 ابحث بالاسم أو البريد الإلكتروني",
                    placeholder="اكتب جزءاً من الاسم أو البريد الإلكتروني..."
                )

                filtered = df.copy()

                if search:
                    filtered = filtered[
                        filtered["الاسم"].astype(str).str.contains(search, case=False, na=False)
                        |
                        filtered["البريد الإلكتروني"].astype(str).str.contains(search, case=False, na=False)
                    ]

                st.dataframe(filtered, use_container_width=True, hide_index=True)

                st.caption(f"إجمالي النتائج المعروضة: {len(filtered)} من أصل {len(df)} مسجل")

                output = BytesIO()

                with pd.ExcelWriter(output, engine="openpyxl") as writer:
                    df.to_excel(writer, index=False, sheet_name="Students")

                st.download_button(
                    label="📥 تحميل بيانات المسجلين (EIA_Academy_Students.xlsx)",
                    data=output.getvalue(),
                    file_name="EIA_Academy_Students.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

            else:
                st.info("لا توجد تسجيلات حتى الآن في قاعدة البيانات.")

        with admin_tab2:
            render_statistical_analysis(
                df=df,
                courses_dict=COURSES,
                levels_list=LEVELS,
                departments_list=DEPARTMENTS,
                navy=NAVY,
                copper=COPPER,
                common_layout=common_layout
            )


# ==========================================
# 9. التذييل
# ==========================================

st.markdown("""
<div style="
    text-align:center;
    padding:28px 0 8px;
    color:#6B8299;
    font-size:12.5px;
    border-top: 1px solid #DCEAF7;
    margin-top: 30px;
">
    <strong style="color:#17365D;">EIA Academy</strong> — الأكاديمية المصرية للإدارة والمحاسبة
    <br>
    منصة التدريب والتطوير المهني والتحليل الإحصائي
</div>
""", unsafe_allow_html=True)