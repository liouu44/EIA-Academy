import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# استيراد مكتبات الإحصاء والتعلم الآلي (المعمل 03 والمعمل 06)
try:
    from scipy import stats
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier, export_text
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import accuracy_score, mean_absolute_error
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False


def generate_demo_dataset(courses_dict, levels_list, departments_list, n_samples=80):
    """
    توليد 80 عينة تجريبية في الذاكرة فقط لأغراض العرض الأكاديمي
    (لا تُحفظ في ملف registrations.xlsx أو Google Sheets إطلاقاً)
    """
    rng = np.random.default_rng(42)
    demo_rows = []
    base_date = datetime(2026, 10, 1)
    track_keys = list(courses_dict.keys())

    for i in range(n_samples):
        level = rng.choice(levels_list, p=[0.18, 0.20, 0.22, 0.22, 0.18])
        if level == "الفرقة الأولى":
            age = int(rng.integers(18, 20))
        elif level == "الفرقة الثانية":
            age = int(rng.integers(19, 21))
        elif level == "الفرقة الثالثة":
            age = int(rng.integers(20, 22))
        elif level == "الفرقة الرابعة":
            age = int(rng.integers(21, 24))
        else:
            age = int(rng.integers(22, 29))

        dept = rng.choice(departments_list, p=[0.30, 0.28, 0.24, 0.10, 0.08])

        if dept == "محاسبة":
            track = rng.choice(track_keys, p=[0.55, 0.15, 0.25, 0.05])
        elif dept == "نظم ومعلومات":
            track = rng.choice(track_keys, p=[0.05, 0.10, 0.45, 0.40])
        elif dept == "إدارة أعمال":
            track = rng.choice(track_keys, p=[0.20, 0.55, 0.20, 0.05])
        else:
            track = rng.choice(track_keys, p=[0.35, 0.25, 0.30, 0.10])

        course = rng.choice(courses_dict[track])
        reg_dt = (
            base_date + timedelta(days=int(rng.integers(0, 60)), hours=int(rng.integers(9, 22)))
        ).strftime("%Y-%m-%d %H:%M")

        demo_rows.append({
            "الاسم": f"نموذج تجريبي {i + 1}",
            "البريد الإلكتروني": f"demo{i + 1}@eia.edu.eg",
            "رقم الهاتف": f"010{rng.integers(10000000, 99999999)}",
            "العمر": age,
            "القسم": dept,
            "المرحلة الدراسية": level,
            "مجال التدريب": track,
            "الدورة": course,
            "تاريخ التسجيل": reg_dt
        })

    return pd.DataFrame(demo_rows)


def render_statistical_analysis(df, courses_dict, levels_list, departments_list, navy="#17365D", copper="#C58B50", common_layout=None):
    """
    الدالة الرئيسية لعرض صفحة التحليل الإحصائي والنماذج الرياضية (Statistical Analysis)
    """
    if common_layout is None:
        common_layout = dict(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font=dict(family="Cairo, sans-serif", color=navy),
            title_font=dict(family="Cairo, sans-serif", size=16, color=navy)
        )

    st.markdown("""
    <div class="section-card">
        <div class="section-header-title">🔬 وحدة التحليل الإحصائي والنماذج الرياضية (Statistical Analysis)</div>
        <div class="section-header-sub">
            تطبيق عملي لمنهجية تحليل البيانات والتعلم الآلي (التحليل الوصفي والارتباط، شجرة القرار Decision Tree، والانحدار الخطي Linear Regression)
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not ML_AVAILABLE:
        st.error(
            "⚠️ مكتبات التحليل الإحصائي (`scikit-learn` و `scipy`) غير مثبتة حالياً. "
            "يرجى تشغيل الأمر: `python -m pip install scikit-learn scipy`"
        )
        return

    data_source = st.radio(
        "اختر مصدر البيانات لإجراء التحليل:",
        [
            f"📁 البيانات الحقيقية للمنصة (العدد الحالي: {len(df)} سجل)",
            "🧪 بيانات محاكاة تعليمية (80 عينة تجريبية - لأغراض العرض الأكاديمي فقط)"
        ],
        horizontal=True
    )

    if "محاكاة" in data_source:
        analysis_df = generate_demo_dataset(courses_dict, levels_list, departments_list, 80)
        st.warning(
            "📌 تنبيه: أنت تعرض الآن تحليلات مبنية على **80 عينة محاكاة تعليمية (Demo)** "
            "في الذاكرة فقط، وقاعدة البيانات الفعلية لم يتم تعديلها."
        )
    else:
        analysis_df = df.copy()

    if len(analysis_df) > 0:
        analysis_df["العمر"] = pd.to_numeric(analysis_df["العمر"], errors="coerce")
        analysis_df = analysis_df.dropna(subset=["العمر", "القسم", "المرحلة الدراسية", "مجال التدريب"]).copy()

    st.divider()

    # ==============================================================
    # 1. هيكل المتغيرات (Variables Mapping: X vs Y)
    # ==============================================================
    st.subheader("1️⃣ هيكل المتغيرات وتحديد المدخلات (X) والمخرجات (Y)")

    st.markdown("""
    <div class="stat-explain-box">
        <strong>القاعدة المنهجية (من معامل التطبيقات):</strong><br>
        • نوع المتغير الهدف (<strong>Target / Y</strong>) هو ما يحدد نوع النموذج: إذا كان <strong>فئويًا (Categorical)</strong> نستخدم نماذج التصنيف مثل <strong>Decision Tree</strong>، وإذا كان <strong>رقميًا مستمرًا (Continuous)</strong> نستخدم نماذج الانحدار مثل <strong>Linear Regression</strong>.<br>
        • الأعمدة التعريفية الشخصية (الاسم، البريد الإلكتروني، رقم الهاتف) يتم <strong>استبعادها (Excluded)</strong> من النماذج لأنها لا تحمل دلالة إحصائية تنبؤية (تمامًا مثل عمود <code>sample_id</code> في المعمل).
    </div>
    """, unsafe_allow_html=True)

    variables_table = pd.DataFrame([
        {"المتغير (العمود)": "العمر", "نوع البيانات": "رقمي (Numeric)", "الدور في التصنيف (Decision Tree)": "مدخل مستقل (X)", "الدور في الانحدار (Linear Regression)": "هدف تابع (Y)"},
        {"المتغير (العمود)": "القسم الدراسي", "نوع البيانات": "تصنيفي (Categorical)", "الدور في التصنيف (Decision Tree)": "مدخل مستقل (X)", "الدور في الانحدار (Linear Regression)": "مدخل مستقل (X)"},
        {"المتغير (العمود)": "المرحلة الدراسية", "نوع البيانات": "تصنيفي ترتيبي (Ordinal)", "الدور في التصنيف (Decision Tree)": "مدخل مستقل (X)", "الدور في الانحدار (Linear Regression)": "مدخل مستقل (X)"},
        {"المتغير (العمود)": "مجال التدريب", "نوع البيانات": "تصنيفي (4 فئات)", "الدور في التصنيف (Decision Tree)": "هدف تابع (Y)", "الدور في الانحدار (Linear Regression)": "مدخل مستقل (X)"},
        {"المتغير (العمود)": "البرنامج التدريبي (الدورة)", "نوع البيانات": "تصنيفي (20 فئة)", "الدور في التصنيف (Decision Tree)": "تحليل وصفي وتكرارات", "الدور في الانحدار (Linear Regression)": "تحليل وصفي وتكرارات"},
        {"المتغير (العمود)": "الاسم / البريد / الهاتف", "نوع البيانات": "نص تعريفي (Identifier)", "الدور في التصنيف (Decision Tree)": "مستبعد (Excluded)", "الدور في الانحدار (Linear Regression)": "مستبعد (Excluded)"}
    ])
    st.dataframe(variables_table, use_container_width=True, hide_index=True)

    if len(analysis_df) < 4:
        st.info(
            f"ℹ️ عدد السجلات الصالحة للتحليل حالياً هو **{len(analysis_df)}** سجل. "
            "يرجى إضافة المزيد من التسجيلات في المنصة (أو اختيار وضع المحاكاة التعليمية أعلاه) لتشغيل المعادلات والنماذج التنبؤية."
        )
        return

    st.divider()

    # ==============================================================
    # 2. التحليل الإحصائي الوصفي والارتباط (Descriptive & Correlation)
    # ==============================================================
    st.subheader("2️⃣ التحليل الإحصائي الوصفي ومعامل الارتباط (Correlation Analysis)")

    analysis_df["الفئة الأكاديمية"] = np.where(
        analysis_df["المرحلة الدراسية"] == "خريج",
        "خريج (Graduate)",
        "طالب مقيد (Undergraduate)"
    )

    col_desc1, col_desc2 = st.columns([1.2, 1])

    with col_desc1:
        cross_tab = pd.crosstab(
            analysis_df["مجال التدريب"],
            analysis_df["الفئة الأكاديمية"],
            margins=True,
            margins_name="الإجمالي"
        )
        st.markdown("**جدول التوزيع المزدوج (Cross-Tabulation): مجال التدريب × الحالة الأكاديمية**")
        st.dataframe(cross_tab, use_container_width=True)

    with col_desc2:
        grouped_chart = (
            analysis_df.groupby(["مجال التدريب", "الفئة الأكاديمية"])
            .size()
            .reset_index(name="العدد")
        )
        fig_corr_bar = px.bar(
            grouped_chart,
            x="مجال التدريب",
            y="العدد",
            color="الفئة الأكاديمية",
            barmode="group",
            color_discrete_sequence=[navy, copper],
            text_auto=True,
            title="مقارنة اهتمامات الطلاب والخريجين"
        )
        fig_corr_bar.update_layout(**common_layout)
        st.plotly_chart(fig_corr_bar, use_container_width=True)

    level_order_map = {
        "الفرقة الأولى": 1,
        "الفرقة الثانية": 2,
        "الفرقة الثالثة": 3,
        "الفرقة الرابعة": 4,
        "خريج": 5
    }
    analysis_df["ترتيب_المرحلة"] = analysis_df["المرحلة الدراسية"].map(level_order_map)
    valid_corr = analysis_df.dropna(subset=["العمر", "ترتيب_المرحلة"])

    st.markdown("**معادلة معامل ارتباط بيرسون (Pearson Correlation Coefficient):**")
    st.latex(r"r = \frac{\sum (X_i - \bar{X})(Y_i - \bar{Y})}{\sqrt{\sum (X_i - \bar{X})^2 \sum (Y_i - \bar{Y})^2}}")

    if len(valid_corr) >= 3 and valid_corr["العمر"].nunique() > 1 and valid_corr["ترتيب_المرحلة"].nunique() > 1:
        r_val, p_val = stats.pearsonr(valid_corr["ترتيب_المرحلة"], valid_corr["العمر"])
        rho_val, _ = stats.spearmanr(valid_corr["ترتيب_المرحلة"], valid_corr["العمر"])

        k1, k2, k3 = st.columns(3)
        k1.metric("معامل بيرسون (r)", f"{r_val:.3f}")
        k2.metric("معامل سبيرمان الرتبي (ρ)", f"{rho_val:.3f}")
        k3.metric("قيمة الدلالة الإحصائية (p-value)", f"{p_val:.4f}")

        strength = "قوية" if abs(r_val) >= 0.7 else ("متوسطة" if abs(r_val) >= 0.4 else "ضعيفة")
        direction = "طردية (موجبة)" if r_val > 0 else "عكسية (سالبة)"
        sig_text = "ذات دلالة إحصائية (p < 0.05)" if p_val < 0.05 else "غير دالة إحصائياً نظراً لصغر حجم العينة"

        st.markdown(f"""
        <div class="stat-explain-box">
            <strong>تفسير النتيجة الإحصائية:</strong><br>
            قيمة معامل الارتباط بين <strong>المرحلة الدراسية (X)</strong> و<strong>العمر (Y)</strong> تساوي <strong>{r_val:.3f}</strong>، مما يدل على وجود علاقة <strong>{direction} {strength}</strong>، وهي <strong>{sig_text}</strong>. منطقيًا، كلما انتقل المتدرب لفرقة دراسية أعلى أو تخرج، زاد متوسط العمر.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("يتطلب حساب معامل الارتباط وجود تنوع في الأعمار والمراحل الدراسية (3 سجلات مختلفة على الأقل).")

    st.divider()

    # ==============================================================
    # 3. نموذج التصنيف: شجرة القرار (Decision Tree - Lab 03)
    # ==============================================================
    st.subheader("3️⃣ نموذج التصنيف: شجرة القرار (Decision Tree Classifier — المعمل 03)")

    st.markdown("""
    <div class="stat-model-card">
        <strong>وصف النموذج والهدف:</strong> التنبؤ بـ <strong>مجال التدريب (Y)</strong> الذي سيفضله المتقدم بناءً على مدخلاته الأكاديمية والشخصية: <strong>العمر + القسم الدراسي + المرحلة الدراسية (X)</strong>.<br>
        <strong>خطوات التنفيذ البرمجي (Pipeline):</strong> <code>X, y</code> ← <code>train_test_split (75% / 25%)</code> ← <code>DecisionTreeClassifier(max_depth=3)</code> ← <code>predict()</code> ← <code>accuracy_score</code>
    </div>
    """, unsafe_allow_html=True)

    col_eq1, col_eq2 = st.columns(2)
    with col_eq1:
        st.markdown("**معادلة نقاء العقدة (Gini Impurity):**")
        st.latex(r"Gini = 1 - \sum_{i=1}^{C} (p_i)^2")
    with col_eq2:
        st.markdown("**معادلة تقييم الدقة (Test Accuracy):**")
        st.latex(r"Accuracy = \frac{\text{Correct Predictions}}{\text{Total Test Samples}} = \frac{\sum (y_{\text{pred}} == y_{\text{test}})}{N_{\text{test}}}")

    feature_cols = ["العمر", "القسم", "المرحلة الدراسية"]
    X_raw = analysis_df[feature_cols]
    y_cls = analysis_df["مجال التدريب"]

    X_encoded = pd.get_dummies(X_raw, columns=["القسم", "المرحلة الدراسية"], drop_first=False)

    class_counts = y_cls.value_counts()
    min_class_count = class_counts.min() if len(class_counts) > 0 else 0

    if len(analysis_df) < 12 or len(class_counts) < 2:
        st.warning(
            "⚠️ لتشغيل نموذج شجرة القرار وتقسيم البيانات (75% تدريب / 25% اختبار)، "
            "يجب توفر 12 سجلاً على الأقل موزعة على مجالين تدريبيين مختلفين أو أكثر."
        )
    else:
        stratify_param = y_cls if min_class_count >= 2 else None

        X_train, X_test, y_train, y_test = train_test_split(
            X_encoded,
            y_cls,
            test_size=0.25,
            random_state=42,
            stratify=stratify_param
        )

        dt_model = DecisionTreeClassifier(max_depth=3, random_state=42)
        dt_model.fit(X_train, y_train)
        y_pred_cls = dt_model.predict(X_test)

        test_acc = accuracy_score(y_test, y_pred_cls)
        correct_count = int((y_pred_cls == y_test).sum())

        most_frequent_class = y_train.mode()[0]
        baseline_acc = accuracy_score(y_test, [most_frequent_class] * len(y_test))

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("عينة التدريب (75%)", f"{len(X_train)} سجل")
        m2.metric("عينة الاختبار (25%)", f"{len(X_test)} سجل")
        m3.metric("دقة النموذج (Test Accuracy)", f"{test_acc:.1%}", f"{correct_count} من {len(y_test)} صحيح")
        m4.metric("المعيار المرجعي (Baseline)", f"{baseline_acc:.1%}")

        st.markdown(f"""
        <div class="stat-explain-box">
            <strong>تفسير النتائج (جاهز للعرض أمام الدكتور):</strong><br>
            • تم تقسيم البيانات بنسبة <strong>75% للتدريب ({len(X_train)} سجل)</strong> و<strong>25% للاختبار ({len(X_test)} سجل)</strong> مع تثبيت <code>random_state=42</code> وعمق شجرة <code>max_depth=3</code> لمنع الحفظ الزائد (Overfitting).<br>
            • حققت شجرة القرار دقة <strong>{test_acc:.1%}</strong> على بيانات الاختبار غير المرئية مقارنة بـ <strong>{baseline_acc:.1%}</strong> للتخمين المرجعي (الفئة الأكثر شيوعاً: {most_frequent_class}).
        </div>
        """, unsafe_allow_html=True)

        col_tree1, col_tree2 = st.columns([1.1, 1])

        with col_tree1:
            st.markdown("**قواعد القرار المستخرجة من الشجرة (Decision Tree Rules):**")
            tree_rules = export_text(dt_model, feature_names=list(X_encoded.columns))
            st.code(tree_rules, language="text")

        with col_tree2:
            st.markdown("**مقارنة التوقعات بالواقع على عينة الاختبار (`Actual vs Predicted`):**")
            comp_df = pd.DataFrame({
                "الاسم": analysis_df.loc[X_test.index, "الاسم"],
                "القسم": analysis_df.loc[X_test.index, "القسم"],
                "الفعلي (Actual)": y_test.values,
                "المتوقع (Predicted)": y_pred_cls
            })
            comp_df["الحالة"] = np.where(
                comp_df["الفعلي (Actual)"] == comp_df["المتوقع (Predicted)"],
                "✔ مطابق",
                "✖ مختلف"
            )
            st.dataframe(comp_df.head(10), use_container_width=True, hide_index=True)

        with st.expander("🎯 جرّب نموذج شجرة القرار بنفسك (محاكاة التنبؤ لطالب جديد)"):
            sim_c1, sim_c2, sim_c3 = st.columns(3)
            with sim_c1:
                sim_age = st.number_input("عمر الطالب", min_value=16, max_value=60, value=21, key="sim_age")
            with sim_c2:
                sim_dept = st.selectbox("القسم الدراسي", departments_list, key="sim_dept")
            with sim_c3:
                sim_level = st.selectbox("المرحلة الدراسية", levels_list, key="sim_level")

            sim_input = pd.DataFrame([{
                "العمر": sim_age,
                "القسم": sim_dept,
                "المرحلة الدراسية": sim_level
            }])
            sim_encoded = pd.get_dummies(sim_input, columns=["القسم", "المرحلة الدراسية"])
            sim_encoded = sim_encoded.reindex(columns=X_encoded.columns, fill_value=0)
            predicted_track = dt_model.predict(sim_encoded)[0]
            proba = dt_model.predict_proba(sim_encoded).max()

            st.success(
                f"📌 **توقع النموذج:** المجال التدريبي الأنسب هو **{predicted_track}** (بدرجة ثقة داخل العقدة: **{proba:.0%}**)"
            )

    st.divider()

    # ==============================================================
    # 4. نموذج الانحدار الخطي (Linear Regression - Lab 06)
    # ==============================================================
    st.subheader("4️⃣ نموذج الانحدار الخطي (Linear Regression — المعمل 06)")

    st.markdown("""
    <div class="stat-model-card">
        <strong>وصف النموذج والهدف:</strong> التنبؤ بمتغير رقمي متصل وهو <strong>العمر (Y)</strong> بناءً على المتغيرات المستقلة: <strong>القسم الدراسي + المرحلة الدراسية + مجال التدريب (X)</strong>.<br>
        <strong>خطوات التنفيذ البرمجي (Pipeline):</strong> <code>X, y</code> ← <code>train_test_split (75% / 25%)</code> ← <code>LinearRegression().fit()</code> ← <code>predict()</code> ← <code>MAE</code>
    </div>
    """, unsafe_allow_html=True)

    col_leq1, col_leq2 = st.columns(2)
    with col_leq1:
        st.markdown("**معادلة الانحدار الخطي المتعدد:**")
        st.latex(r"\hat{y} = \beta_0 + \beta_1 X_1 + \beta_2 X_2 + \dots + \beta_p X_p")
    with col_leq2:
        st.markdown("**معادلة متوسط الخطأ المطلق (MAE):**")
        st.latex(r"MAE = \frac{1}{n} \sum_{i=1}^{n} |y_i - \hat{y}_i|")

    if len(analysis_df) < 12:
        st.warning(
            "⚠️ يتطلب نموذج الانحدار الخطي 12 سجلاً على الأقل لإجراء التقسيم وتقييم خطأ التنبؤ MAE."
        )
    else:
        X_reg_raw = analysis_df[["القسم", "المرحلة الدراسية", "مجال التدريب"]]
        y_reg = analysis_df["العمر"]

        X_reg_encoded = pd.get_dummies(X_reg_raw, drop_first=True)

        Xr_train, Xr_test, yr_train, yr_test = train_test_split(
            X_reg_encoded,
            y_reg,
            test_size=0.25,
            random_state=42
        )

        lr_model = LinearRegression()
        lr_model.fit(Xr_train, yr_train)
        yr_pred = lr_model.predict(Xr_test)

        model_mae = mean_absolute_error(yr_test, yr_pred)

        train_median = float(yr_train.median())
        baseline_pred = [train_median] * len(yr_test)
        baseline_mae = mean_absolute_error(yr_test, baseline_pred)

        r1, r2, r3 = st.columns(3)
        r1.metric("خطأ النموذج (Linear Regression MAE)", f"{model_mae:.2f} سنة")
        r2.metric(f"الخطأ المرجعي (Baseline Median = {train_median:.1f})", f"{baseline_mae:.2f} سنة")
        diff_mae = baseline_mae - model_mae
        r3.metric(
            "مقدار التحسن في التنبؤ",
            f"{abs(diff_mae):.2f} سنة",
            delta="تفوق النموذج على الوسيط" if diff_mae > 0 else "الوسيط أقل خطأً (بيانات محدودة)",
            delta_color="normal" if diff_mae > 0 else "inverse"
        )

        comparison_lr = pd.DataFrame({
            "الاسم": analysis_df.loc[Xr_test.index, "الاسم"],
            "المرحلة الدراسية": analysis_df.loc[Xr_test.index, "المرحلة الدراسية"],
            "العمر الفعلي (Actual)": yr_test.values,
            "العمر المتوقع (Predicted)": np.round(yr_pred, 2),
            "الخطأ المطلق (abs_error)": np.round(np.abs(yr_test.values - yr_pred), 2)
        })

        st.markdown("**جدول مقارنة التوقعات الفردية وحساب الخطأ المطلق (`abs_error`):**")
        st.dataframe(comparison_lr.head(10), use_container_width=True, hide_index=True)

        st.markdown(f"""
        <div class="stat-explain-box">
            <strong>تفسير نموذج الانحدار الخطي:</strong><br>
            • متوسط الخطأ المطلق للنموذج هو <strong>{model_mae:.2f} سنة</strong>، أي أن توقع النموذج لعمر المتدرب يبتعد عن العمر الحقيقي بمتوسط {model_mae:.2f} سنة فقط.<br>
            • عند المقارنة بالمعيار المرجعي (الوسيط الحسابي لعينة التدريب = {train_median:.1f} سنة والذي حقق MAE = {baseline_mae:.2f})، يتضح أن النموذج {"<strong>نجح في تقليل خطأ التنبؤ</strong> بفضل ارتباط المرحلة الدراسية بالعمر." if diff_mae > 0 else "<strong>يحتاج إلى حجم بيانات أكبر</strong> لتحقيق تفوق على الوسيط."}
        </div>
        """, unsafe_allow_html=True)