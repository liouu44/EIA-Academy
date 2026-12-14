import os
import json
import urllib.request
import pandas as pd
import streamlit as st

# رابط Web App الخاص بـ Google Apps Script المرتبط بشيت EIA_Academy_DB
APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbxzg1J6xxS5bv6tBqGTmiEQvDKrVqkEsNYHpT71pc3Es5dHCH5zr-w-Kz80p830AXZW/exec"
LOCAL_EXCEL_FILE = "registrations.xlsx"

COLUMNS = [
    "الاسم",
    "البريد الإلكتروني",
    "رقم الهاتف",
    "العمر",
    "القسم",
    "المرحلة الدراسية",
    "مجال التدريب",
    "الدورة",
    "تاريخ التسجيل"
]


def clean_and_validate_dataframe(df):
    """
    المرحلة الثالثة: تطوير جودة البيانات (Data Quality & Cleaning)
    - إزالة الصفوف الفارغة تماماً
    - توحيد النصوص والمسافات
    - الحفاظ على تنسيق رقم الهاتف (11 رقماً)
    - إزالة التكرار بناءً على البريد الإلكتروني
    - التحقق من صحة الأعمار
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=COLUMNS)

    cleaned = df.copy()

    for col in COLUMNS:
        if col not in cleaned.columns:
            cleaned[col] = None

    cleaned = cleaned[COLUMNS]
    cleaned = cleaned.dropna(how="all")

    if cleaned.empty:
        return pd.DataFrame(columns=COLUMNS)

    # تنظيف النصوص
    text_cols = ["الاسم", "البريد الإلكتروني", "القسم", "المرحلة الدراسية", "مجال التدريب", "الدورة", "تاريخ التسجيل"]
    for col in text_cols:
        cleaned[col] = cleaned[col].astype(str).str.strip()
        cleaned.loc[cleaned[col].isin(["None", "nan", "NaN", ""]), col] = None

    cleaned["البريد الإلكتروني"] = cleaned["البريد الإلكتروني"].str.lower()

    # معالجة رقم الهاتف وإرجاع الصفر الأيسر إن سقط
    def fix_phone(val):
        if pd.isna(val):
            return None
        s = str(val).strip().replace(".0", "")
        if len(s) == 10 and s.startswith("1"):
            s = "0" + s
        return s

    cleaned["رقم الهاتف"] = cleaned["رقم الهاتف"].apply(fix_phone)

    # التحقق من صحة العمر (بين 15 و 70)
    cleaned["العمر"] = pd.to_numeric(cleaned["العمر"], errors="coerce")
    cleaned.loc[(cleaned["العمر"] < 15) | (cleaned["العمر"] > 70), "العمر"] = None

    # إزالة التكرار حسب البريد الإلكتروني مع الإبقاء على أحدث تسجيل
    cleaned = cleaned.dropna(subset=["البريد الإلكتروني"])
    cleaned = cleaned.drop_duplicates(subset=["البريد الإلكتروني"], keep="last")

    return cleaned.reset_index(drop=True)


def load_data():
    """
    قراءة البيانات من Google Sheets أونلاين عبر Apps Script،
    وإذا انقطع الإنترنت يتم التحويل تلقائياً لملف Excel المحلي.
    """
    if APPS_SCRIPT_URL:
        try:
            req = urllib.request.Request(APPS_SCRIPT_URL, method="GET")
            with urllib.request.urlopen(req, timeout=12) as response:
                raw_text = response.read().decode("utf-8")
                rows = json.loads(raw_text)

                if not rows or len(rows) <= 1:
                    return pd.DataFrame(columns=COLUMNS), "online"

                headers = [str(h).strip() for h in rows[0]]
                data_rows = rows[1:]
                raw_df = pd.DataFrame(data_rows, columns=headers)
                return clean_and_validate_dataframe(raw_df), "online"
        except Exception as e:
            st.warning(f"⚠️ تعذر الاتصال بـ Google Sheets ({e})، تم التحويل للتخزين المحلي مؤقتاً.")

    # الوضع المحلي (Fallback)
    if os.path.exists(LOCAL_EXCEL_FILE):
        try:
            local_df = pd.read_excel(LOCAL_EXCEL_FILE, dtype={"رقم الهاتف": str})
            return clean_and_validate_dataframe(local_df), "local"
        except Exception:
            st.error("تعذر قراءة ملف البيانات المحلي registrations.xlsx.")

    return pd.DataFrame(columns=COLUMNS), "local"


def save_new_student(new_student_dict, current_df):
    """
    حفظ طالب جديد في Google Sheets أونلاين فوراً (مع نسخة احتياطية محلية)
    """
    updated_df = pd.concat([current_df, pd.DataFrame([new_student_dict])], ignore_index=True)
    updated_df = clean_and_validate_dataframe(updated_df)

    if APPS_SCRIPT_URL:
        try:
            row_values = [
                str(new_student_dict.get("الاسم", "")),
                str(new_student_dict.get("البريد الإلكتروني", "")),
                "'" + str(new_student_dict.get("رقم الهاتف", "")),
                int(new_student_dict.get("العمر", 20)),
                str(new_student_dict.get("القسم", "")),
                str(new_student_dict.get("المرحلة الدراسية", "")),
                str(new_student_dict.get("مجال التدريب", "")),
                str(new_student_dict.get("الدورة", "")),
                str(new_student_dict.get("تاريخ التسجيل", ""))
            ]
            payload = json.dumps(row_values).encode("utf-8")
            req = urllib.request.Request(
                APPS_SCRIPT_URL,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=12) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                if res_data.get("status") == "success":
                    return updated_df, "online"
        except Exception as e:
            st.warning(f"⚠️ تعذر الحفظ في Google Sheets ({e})، تم الحفظ محلياً.")

    updated_df.to_excel(LOCAL_EXCEL_FILE, index=False, engine="openpyxl")
    return updated_df, "local"