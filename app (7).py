import html
import io
import json
import re
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Advanced Sales Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# Color system (one source of truth)
#   Brand      : navy / navy2
#   Series     : target (slate)  vs  actual (teal)
#   Status     : green >= 100 | amber 80-99 | red < 80
#   Products   : 4 clearly distinguishable hues
# ---------------------------------------------------------
C = {
    "navy": "#0B2545",
    "navy2": "#13315C",
    "teal": "#0E9F8E",
    "orange": "#F59E0B",
    "blue": "#38BDF8",
    "deep": "#1E3A8A",
    "bg": "#F1F5F9",
    "white": "#FFFFFF",
    "text": "#0F2540",
    "muted": "#52637A",
    "border": "#D9E2EC",
    "red": "#DC2626",
    "green": "#16A34A",
    "amber": "#D97706",
    "gray": "#E2E8F0",
    "target": "#334E68",
    "actual": "#0E9F8E",
}

PRODUCTS = ["Min", "Syn", "DEO", "Fluids"]

PCOLORS = {
    "Min": C["deep"],
    "Syn": C["orange"],
    "DEO": C["teal"],
    "Fluids": C["blue"],
}

MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

MONTH_AR = dict(zip(
    MONTHS,
    [
        "يناير", "فبراير", "مارس", "أبريل",
        "مايو", "يونيو", "يوليو", "أغسطس",
        "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"
    ]
))

# =========================================================
# COMPANY BRANDING (ترويسة كشف الحساب)
# =========================================================
COMPANY_AR = "شركة توتال السعودية للمنتجات البترولية المحدودة"
COMPANY_EN = "Saudi Total Petroleum Products Co. Ltd"
LOGO_B64 = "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"

TEXT = {
    "ar": {
        "title": "لوحة تحكم الأداء البيعي المتقدم",
        "subtitle": "تحليل شامل للمستهدف والمبيعات الفعلية",
        "data": "📂 مصدر البيانات",
        "upload": "ارفع ملف Excel",
        "filters": "🎛️ الفلاتر التفاعلية",
        "year": "📅 السنة",
        "products": "🛢️ المنتجات",
        "quarters": "🗓️ الأرباع",
        "target": "🎯 المستهدف",
        "actual": "💰 الفعلي",
        "achievement": "📈 معدل الإنجاز",
        "remaining": "⏳ المتبقي",
        "best_month": "🏆 أفضل شهر",
        "best_product": "⭐ أفضل منتج",
        "monthly": "الأداء الشهري لعام",
        "half": "تحليل النصف السنوي",
        "quarter": "تحليل الربع السنوي",
        "month": "تحليل الشهر",
        "variance": "⚖️ الفرق",
        "product_perf": "أداء المنتجات بالطن",
        "total_chart": "الإجمالي بالطن (فعلي مقابل مستهدف)",
        "daily": "جدول تحليل المبيعات اليومية",
        "daily_total": "إجمالي المبيعات اليومية",
        "active_customers": "العملاء النشطة",
        "qty_title": "كميات المنتجات",
        "area_title": "المبيعات حسب المنطقة",
        "year_analysis": "تحليل السنة",
        "area_pick": "المناطق المعروضة (احذف منطقة لإخفائها)",
        "area_prods": "تفصيل المنتجات",
        "area_sort": "الترتيب حسب",
        "sort_cartons": "الكراتين",
        "sort_amount": "المبيعات",
        "sort_customers": "العملاء",
        "area_none": "اختر منطقة واحدة على الأقل لعرضها.",
        "area_boxes": "كميات المنتجات للمناطق المختارة",
        "area_pick_hint": "اضغط على أي مربع لعرض توزيعه على المناطق",
        "th_date": "التاريخ",
        "th_invoice": "الفاتورة",
        "prod_hint": "اضغط على أي منتج لعرض فواتيره",
        "price_list": "عرض الأسعار",
        "pl_cat": "الفئة",
        "pl_unhide": "↺ إظهار المخفية ({n})",
        "pl_hidden_note": "الأصناف المتاحة: {m} · المستبعدة (مخفية في الإكسل): {n}",
        "pl_dl2": "🖨️ تنزيل قائمة الأسعار كاملة بدون كميات (صورة)",
        "pl_customer": "العميل:",
        "pl_clear": "مسح الكميات",
        "pl_items": "الأصناف",
        "pl_count": "{n} صنف · {q} وحدة",
        "pl_all": "الكل",
        "pl_dl": "📸 تنزيل عرض السعر كصورة (PNG)",
        "pl_missing": "لم أجد شيت «Total price» أو عمود Description في الملف.",
        "pl_note": "الأسعار بالريال السعودي (SAR) · الصافي قبل الضريبة · الإجمالي = الكمية × الصافي",
        "th_code": "الكود",
        "th_desc": "الوصف",
        "th_price": "السعر",
        "th_net": "الصافي",
        "th_vat": "بعد الضريبة",
        "th_disc": "الخصم",
        "th_qty": "الكمية",
        "th_tot": "الإجمالي",
        "pl_before": "الإجمالي قبل الضريبة",
        "pl_vatl": "ضريبة القيمة المضافة 15%",
        "pl_after": "الإجمالي بعد الضريبة",
        "area_dist": "توزيع {p} على المناطق",
        "area_shown": "المعروض: {c} كرتون من {tc} · {amt} SAR · {n} من {m} منطقة",
        "share": "النسبة",
        "sales": "المبيعات",
        "customers": "العملاء",
        "hint_details": "اضغط لعرض تفاصيل المبيعات",
        "th_customer": "العميل",
        "th_invoices": "الفواتير",
        "th_cartons": "الكراتين",
        "th_sales": "المبيعات (SAR)",
        "total": "الإجمالي",
        "area_label": "المنطقة",
        "area_empty": "لا توجد مبيعات مسجّلة بمناطق في هذه الفترة.",
        "audit_title": "🔎 تدقيق الكراتين — {n} صف فيه فرق بين المنتجات والكمية الإجمالية",
        "audit_note": "الكراتين في المناطق ومربعات المنتجات تُجمع من أعمدة المنتجات (Min / Syn / DEO / Fluids)، بينما كشف الحساب يعتمد عمود الكمية الإجمالية. هذه الصفوف يختلف فيها الرقمان، وغالباً فيها خطأ إدخال في خلية أحد المنتجات.",
        "p_monthly": "شهري",
        "p_quarterly": "ربع سنوي",
        "p_half": "نصف سنوي",
        "p_yearly": "سنوي",
        "sheet_dl": "📸 تنزيل التحليل كصورة (PNG)",
        "sheet_issued": "تاريخ الإصدار",
        "sheet_note": "الكميات بالطن في الرسم والدوائر وبالكرتون في المربعات والمناطق",
        "sheet_target": "المستهدف",
        "sheet_actual": "الفعلي",
        "sheet_rate": "الإنجاز",
        "sheet_var": "الفرق",
        "qty_unit": "كرتون",
        "qty_total": "إجمالي الكمية",
        "tables": "الجداول التحليلية",
        "export": "تصدير التقارير",
        "download": "تحميل التقرير الشامل (Excel)",
        "no_data": "⚠️ لا توجد بيانات متاحة لهذه الفترة.",
        "select_half": "📆 اختر النصف",
        "select_quarter": "🗓️ اختر الربع",
        "select_month": "📅 اختر الشهر",
        "sales_count": "عدد العمليات",
        "total_i": "إجمالي الكمية",
        "customer_count": "عدد العملاء",
        "total_amount": "مبلغ المبيعات (SAR)",
        "all": "الكل",
        "na": "غير متاحة",
        "holiday": "إجازة",
        "holiday_note": "لا توجد مبيعات في شهر",
        "no_sales_yet": "لا توجد مبيعات مسجلة بعد في شهر",
        "footer": "العملة: ريال سعودي (SAR) · لوحة الأداء البيعي",
    },

    "en": {
        "title": "Advanced Sales Performance Dashboard",
        "subtitle": "Comprehensive analysis of targets and actual sales",
        "data": "📂 Data Source",
        "upload": "Upload Excel file",
        "filters": "🎛️ Interactive Filters",
        "year": "📅 Year",
        "products": "🛢️ Products",
        "quarters": "🗓️ Quarters",
        "target": "🎯 Target",
        "actual": "💰 Actual",
        "achievement": "📈 Achievement",
        "remaining": "⏳ Remaining",
        "best_month": "🏆 Best Month",
        "best_product": "⭐ Best Product",
        "monthly": "Monthly Performance for",
        "half": "Half-Year Analysis",
        "quarter": "Quarter Analysis",
        "month": "Month Analysis",
        "variance": "⚖️ Variance",
        "product_perf": "Products Performance (tons)",
        "total_chart": "Total in tons (Actual vs Target)",
        "daily": "Daily Sales Table Breakdown",
        "daily_total": "Daily Sales Total",
        "active_customers": "Active Customers",
        "qty_title": "Product Quantities",
        "area_title": "Sales by Area",
        "year_analysis": "Year Analysis",
        "area_pick": "Visible areas (remove one to hide it)",
        "area_prods": "Product breakdown",
        "area_sort": "Sort by",
        "sort_cartons": "Cartons",
        "sort_amount": "Sales",
        "sort_customers": "Customers",
        "area_none": "Select at least one area to display.",
        "area_boxes": "Product quantities for the selected areas",
        "area_pick_hint": "Tap any box to see its distribution across areas",
        "th_date": "Date",
        "th_invoice": "Invoice",
        "prod_hint": "Tap a product to see its invoices",
        "price_list": "Price List",
        "pl_cat": "Category",
        "pl_unhide": "↺ Show hidden ({n})",
        "pl_hidden_note": "Available items: {m} · Excluded (hidden in Excel): {n}",
        "pl_dl2": "🖨️ Download full price list without quantities (image)",
        "pl_customer": "Customer:",
        "pl_clear": "Clear quantities",
        "pl_items": "Items",
        "pl_count": "{n} items · {q} units",
        "pl_all": "All",
        "pl_dl": "📸 Download price list as image (PNG)",
        "pl_missing": "Could not find the 'Total price' sheet or a Description column.",
        "pl_note": "Prices in SAR · net price before VAT · after VAT 15%",
        "th_code": "Code",
        "th_desc": "Description",
        "th_price": "Price",
        "th_net": "Net",
        "th_vat": "After VAT",
        "th_disc": "Disc.",
        "th_qty": "Qty",
        "th_tot": "Total",
        "pl_before": "Total before VAT",
        "pl_vatl": "VAT 15%",
        "pl_after": "Total after VAT",
        "area_dist": "{p} distribution by area",
        "area_shown": "Showing: {c} cartons of {tc} · {amt} SAR · {n} of {m} areas",
        "share": "Share",
        "sales": "Sales",
        "customers": "Customers",
        "hint_details": "Tap to view sales details",
        "th_customer": "Customer",
        "th_invoices": "Invoices",
        "th_cartons": "Cartons",
        "th_sales": "Sales (SAR)",
        "total": "Total",
        "area_label": "Area",
        "area_empty": "No area-based sales recorded for this period.",
        "audit_title": "🔎 Carton audit — {n} rows differ between products and total quantity",
        "audit_note": "Cartons in areas and product boxes are summed from the product columns (Min / Syn / DEO / Fluids), while the customer statement uses the Total Quantities column. These rows have different values, usually a data-entry error in a product cell.",
        "p_monthly": "Monthly",
        "p_quarterly": "Quarterly",
        "p_half": "Half-year",
        "p_yearly": "Yearly",
        "sheet_dl": "📸 Download analysis as image (PNG)",
        "sheet_issued": "Issued",
        "sheet_note": "Tons in the chart and donuts, cartons in the boxes and areas",
        "sheet_target": "Target",
        "sheet_actual": "Actual",
        "sheet_rate": "Achievement",
        "sheet_var": "Variance",
        "qty_unit": "cartons",
        "qty_total": "Total Quantity",
        "tables": "Detailed Analytical Tables",
        "export": "Export Reports",
        "download": "Download Comprehensive Report (Excel)",
        "no_data": "⚠️ No data available for this period.",
        "select_half": "📆 Select half-year",
        "select_quarter": "🗓️ Select quarter",
        "select_month": "📅 Select month",
        "sales_count": "Transactions",
        "total_i": "Total Quantities",
        "customer_count": "Customers",
        "total_amount": "Sales Amount (SAR)",
        "all": "All",
        "na": "N/A",
        "holiday": "Holiday",
        "holiday_note": "No sales in",
        "no_sales_yet": "No sales recorded yet in",
        "footer": "Currency: Saudi Riyal (SAR) · Sales Performance Dashboard",
    },
}

# =========================================================
# 2. CSS DESIGN
# =========================================================

st.markdown(f"""
<style>
/* ---------- Base ---------- */
.stApp {{
    background:{C['bg']};
    color:{C['text']};
}}

.block-container {{
    max-width:1600px;
    padding:1rem 1.25rem 2rem;
}}

h1,h2,h3,h4,h5,h6 {{
    color:{C['text']};
}}

.stApp label,
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stWidgetLabel"] p {{
    color:{C['muted']} !important;
    font-weight:600;
}}

/* ---------- Metrics ---------- */
div[data-testid="stMetric"] {{
    background:{C['white']};
    border:1px solid {C['border']};
    border-inline-start:4px solid {C['teal']};
    border-radius:12px;
    padding:10px 12px;
    box-shadow:0 2px 8px rgba(11,37,69,.06);
    min-height:84px;
}}

div[data-testid="stMetricLabel"] {{
    color:{C['muted']};
    font-weight:700;
    font-size:.78rem;
}}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {{
    white-space:normal !important;
    overflow:visible !important;
    text-overflow:clip !important;
    line-height:1.25;
}}

div[data-testid="stMetricValue"] {{
    color:{C['navy']};
    font-weight:800;
    font-size:clamp(1.05rem,1.7vw,1.55rem);
}}

/* ---------- Header ---------- */
.dashboard-header {{
    background:linear-gradient(112deg,#0B2545 0%,#13315C 62%,#0E8C8C 100%);
    border-radius:15px;
    padding:18px 24px;
    color:white;
    margin-bottom:15px;
    box-shadow:0 6px 18px rgba(11,37,69,.18);
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:12px;
}}

.dashboard-header h1 {{
    color:white!important;
    margin:0;
    font-size:clamp(1.2rem,2.4vw,2rem);
}}

.dashboard-header p {{
    color:#CFE0F1;
    margin:4px 0 0;
    font-size:.9rem;
}}

.year-pill {{
    color:white;
    font-weight:750;
    white-space:nowrap;
    padding:8px 14px;
    border:1px solid #ffffff40;
    border-radius:10px;
    background:#ffffff18;
}}

.section-heading {{
    background:linear-gradient(100deg,{C['navy']},{C['navy2']});
    color:white;
    padding:10px 14px;
    border-radius:11px;
    margin:4px 0 10px;
    font-size:1rem;
    font-weight:750;
}}

.panel-heading {{
    background:linear-gradient(100deg,{C['navy']},{C['navy2']});
    color:white;
    padding:10px 14px;
    border-radius:10px;
    margin:0 0 10px;
    font-size:0.95rem;
    font-weight:750;
    min-height:44px;
    display:flex;
    align-items:center;
}}

.holiday-badge {{
    background:#FEF3C7;
    border:1px solid {C['orange']};
    color:#92400E;
    padding:10px 14px;
    border-radius:10px;
    font-weight:750;
    font-size:0.92rem;
    margin:6px 0 10px;
    display:block;
    text-align:center;
}}

/* إخفاء تذييل Streamlit الافتراضي */
footer {{
    visibility:hidden;
}}

.app-footer {{
    text-align:center;
    color:{C['muted']};
    font-size:.78rem;
    padding:14px 0 4px;
    border-top:1px solid {C['border']};
    margin-top:18px;
}}

/* ---------- Cards: كل بانل داخل بطاقة بيضاء ---------- */
div[class*="st-key-card_"] {{
    background:{C['white']};
    border:1px solid {C['border']};
    border-radius:16px;
    padding:12px 14px 10px;
    box-shadow:0 4px 14px rgba(11,37,69,.07);
}}

/* عرض الأسعار: ارتفاع الحاوية يتبع ارتفاع الإطار فلا يتراكب على ما بعده */
div[class*="st-key-card_pricelist"] div[data-testid="stElementContainer"],
div[class*="st-key-card_pricelist"] div:has(> iframe),
div[class*="st-key-card_cmsheet"] div[data-testid="stElementContainer"],
div[class*="st-key-card_cmsheet"] div:has(> iframe) {{
    height:auto !important;
    min-height:0 !important;
}}

/* إجمالي المبيعات اليومية داخل تحليل الشهر: بلا بطاقة، بنفس نمط عناوين الأقسام */
div[class*="st-key-card_daily_totals"] {{
    background:transparent !important;
    border:0 !important;
    box-shadow:none !important;
    padding:0 !important;
}}

/* ---------- شريط العنوان + القائمة المنسدلة (الصف فقط) ---------- */
div[class*="st-key-hdr_"] {{
    background:linear-gradient(100deg,{C['navy']},{C['navy2']});
    border-radius:10px;
    padding:6px 10px;
    margin-bottom:10px;
    min-height:44px;
}}

div[class*="st-key-hdr_"] div[data-testid="stHorizontalBlock"] {{
    align-items:center;
}}

div[class*="st-key-hdr_"] div[data-testid="stSelectbox"] {{
    width:100%;
    margin:0 !important;
}}

div[class*="st-key-hdr_"] div[data-baseweb="select"] > div {{
    min-height:32px !important;
    height:32px !important;
    border-radius:7px !important;
    border:1px solid rgba(255,255,255,.40) !important;
    background-color:rgba(255,255,255,.14) !important;
    padding-top:0 !important;
    padding-bottom:0 !important;
}}

div[class*="st-key-hdr_"] div[data-baseweb="select"] * {{
    color:white !important;
    font-weight:750 !important;
    font-size:.85rem !important;
}}

div[class*="st-key-hdr_"] div[data-baseweb="select"] svg {{
    fill:white !important;
}}

/* ---------- منع قص الدوائر والرسوم عند حواف الأعمدة ---------- */
div[data-testid="stPlotlyChart"],
div[data-testid="stPlotlyChart"] .js-plotly-plot,
div[data-testid="stPlotlyChart"] .main-svg {{
    overflow:visible !important;
}}

.pct-legend {{
    display:flex;
    flex-wrap:wrap;
    gap:14px;
    justify-content:center;
    font-size:.78rem;
    color:{C['muted']};
    margin:2px 0 6px;
}}

.pct-legend span::before {{
    content:"";
    display:inline-block;
    width:9px;
    height:9px;
    border-radius:50%;
    margin-inline-end:5px;
    background:var(--c);
}}

/* ---------- دوائر الإنجاز (شبكة SVG ثابتة لا تتبعثر) ---------- */
.dn-grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    align-items: center;
    justify-items: center;
    padding: 4px 0;
    height: 232px;
}}

.dn {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
    text-align: center;
}}

.dn svg {{
    display: block;
    width: 86px;
    height: 86px;
}}

.dn-sub {{
    font-size: .66rem;
    font-weight: 700;
    color: {C['muted']};
    direction: ltr;
    white-space: nowrap;
    margin-top: 2px;
}}

/* ---------- مربعات الكميات بالكرتون ---------- */
.qty-grid {{
    display:grid;
    grid-template-columns:repeat(auto-fit, minmax(76px, 1fr));
    gap:8px;
    margin:4px 0 6px;
}}

.qty-box {{
    background:{C['white']};
    border:1px solid {C['border']};
    border-top:4px solid var(--c);
    border-radius:12px;
    padding:9px 6px 8px;
    text-align:center;
    box-shadow:0 2px 8px rgba(11,37,69,.06);
}}

.qty-name {{
    font-size:.74rem;
    font-weight:700;
    color:{C['muted']};
}}

.qty-val {{
    font-size:1.12rem;
    font-weight:800;
    color:{C['navy']};
    direction:ltr;
    line-height:1.35;
}}

.qty-unit {{
    font-size:.64rem;
    font-weight:600;
    color:{C['muted']};
}}

.qty-total {{
    background:linear-gradient(100deg,{C['navy']},{C['navy2']});
    border-color:{C['navy']};
    border-top-color:{C['teal']};
}}

.qty-total .qty-name,
.qty-total .qty-val,
.qty-total .qty-unit {{
    color:#FFFFFF;
}}

/* ---------- المبيعات حسب المنطقة ---------- */
.area-list {{ display:flex; flex-direction:column; gap:8px; margin:4px 0 6px; }}
.area-row {{
    background:{C['white']};
    border:1px solid {C['border']};
    border-inline-start:4px solid var(--c);
    border-radius:12px;
    padding:9px 12px 8px;
    box-shadow:0 2px 8px rgba(11,37,69,.06);
}}
.area-top {{ display:flex; justify-content:space-between; align-items:baseline; gap:8px; }}
.area-name {{ font-weight:800; color:{C['navy']}; font-size:.92rem; }}
.area-qty {{ font-weight:800; color:{C['navy']}; font-size:1rem; direction:ltr; white-space:nowrap; }}
.area-qty small {{ font-weight:600; color:{C['muted']}; font-size:.66rem; }}
.area-bar {{ height:7px; background:#E2E8F0; border-radius:99px; margin:6px 0 5px; overflow:hidden; }}
.area-bar > span {{ display:block; height:100%; background:var(--c); border-radius:99px; }}
.area-prods {{ display:grid; grid-template-columns:repeat(4, 1fr); gap:6px; margin:2px 0 6px; }}
.area-prods .ap {{ background:#F8FAFC; border:1px solid {C['border']}; border-top:3px solid var(--c);
    border-radius:8px; text-align:center; padding:3px 2px 2px; }}
.area-prods .ap span {{ display:block; font-size:.62rem; font-weight:700; color:{C['muted']}; }}
.area-prods .ap b {{ font-size:.86rem; color:{C['navy']}; direction:ltr; }}
details.area-row > summary {{ list-style:none; cursor:pointer; outline:none; }}
details.area-row > summary::-webkit-details-marker {{ display:none; }}
.area-hint {{ font-size:.66rem; font-weight:700; color:{C['teal']}; margin-top:5px; }}
.area-hint::after {{ content:" ▾"; }}
details.area-row[open] .area-hint::after {{ content:" ▴"; }}
.area-det {{ margin-top:8px; max-height:300px; overflow:auto; border-top:1px dashed {C['border']}; padding-top:6px; }}
.area-tbl {{ width:100%; border-collapse:collapse; font-size:.74rem; }}
.area-tbl th {{ background:{C['navy']}; color:#fff; padding:5px 6px; font-weight:700; position:sticky; top:0; }}
.area-tbl td {{ padding:5px 6px; border-bottom:1px solid #EDF2F7; text-align:center; }}
.area-tbl td:first-child, .area-tbl th:first-child {{ text-align:right; }}
.area-tbl tr.tt td {{ background:#EAF0F7; font-weight:800; color:{C['navy']}; }}
.area-meta {{ display:flex; flex-wrap:wrap; gap:4px 12px; font-size:.72rem; font-weight:600; color:{C['muted']}; }}
.area-meta b {{ color:{C['navy']}; direction:ltr; unicode-bidi:plaintext; }}

/* ---------- كشف حساب العميل ---------- */
.stmt-banner {{
    background:linear-gradient(100deg,{C['navy']},{C['navy2']});
    border-radius:12px;
    border-inline-start:5px solid {C['teal']};
    padding:10px 14px;
    margin:6px 0 10px;
    color:#FFFFFF;
}}

.stmt-name {{
    font-weight:800;
    font-size:1rem;
    line-height:1.4;
}}

.stmt-meta {{
    font-size:.76rem;
    color:#CFE0F1;
    margin-top:2px;
}}

/* ---------- Dataframe / tabs / radio ---------- */
div[data-testid="stDataFrame"] {{
    border:1px solid {C['border']};
    border-radius:10px;
    overflow:hidden;
}}

button[data-baseweb="tab"] {{
    color:{C['muted']};
    font-weight:700;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color:{C['teal']};
}}

div[data-baseweb="tab-highlight"] {{
    background-color:{C['teal']} !important;
}}

hr {{
    border:0;
    border-top:1px solid {C['border']};
    margin:0.85rem 0;
}}

@media(max-width:700px) {{
    .block-container {{
        padding:.6rem .55rem 1.5rem;
    }}
    .dashboard-header {{
        padding:13px;
    }}
    div[class*="st-key-card_"] {{
        padding:8px 8px 6px;
    }}
}}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. LANGUAGE
# =========================================================

lang_choice = st.sidebar.selectbox(
    "🌍 Language / اللغة",
    ["العربية", "English"],
    index=0
)

lang = "ar" if lang_choice == "العربية" else "en"
t = TEXT[lang]

# =========================================================
# 4. READ EXCEL WORKBOOK
# =========================================================

@st.cache_data(show_spinner=False)
def load_sheets(file_bytes, filename):
    try:
        engine = "pyxlsb" if filename.lower().endswith(".xlsb") else None
        book = pd.ExcelFile(io.BytesIO(file_bytes), engine=engine)
        result = {}
        for name in book.sheet_names:
            df = pd.read_excel(book, sheet_name=name, header=0)
            df.columns = [
                str(c).strip() if not pd.isna(c) else f"Unnamed_{i}"
                for i, c in enumerate(df.columns)
            ]
            result[name] = df
        return result
    except Exception as exc:
        return {"__ERROR__": pd.DataFrame({"error": [str(exc)]})}


# =========================================================
# 5. TARGET SHEET PROCESSING
# =========================================================

def parse_target(raw):
    if raw is None or raw.empty:
        return None

    header_pos = None
    for pos, (_, row) in enumerate(raw.iterrows()):
        vals = [str(val).strip() for val in row.values if pd.notna(val)]
        if "Min" in vals and "Syn" in vals:
            header_pos = pos
            break

    if header_pos is None:
        return None

    year_row = raw.iloc[header_pos - 1] if header_pos > 0 else pd.Series(raw.columns)
    prod_row = raw.iloc[header_pos]

    mapping = {}
    current_year = None

    for j in range(2, len(raw.columns)):
        year_text = str(year_row.iloc[j])
        for y in range(2024, 2031):
            if str(y) in year_text:
                current_year = y
                break
        prod = str(prod_row.iloc[j]).strip()
        if prod in PRODUCTS and current_year is not None:
            mapping[j] = (current_year, prod)

    qmap = {m: f"Q{(i // 3) + 1}" for i, m in enumerate(MONTHS)}
    hmap = {m: ("H1" if i < 6 else "H2") for i, m in enumerate(MONTHS)}

    records = []
    current_month = None

    for _, row in raw.iloc[header_pos + 1:].iterrows():
        c0 = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ""
        c1 = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else ""

        if any(x in c0.lower() for x in ["total", "annual", "ytd"]):
            break

        if c0 in MONTHS:
            current_month = c0

        if current_month and c1 in ["Target", "Actual"]:
            for j, (year, product) in mapping.items():
                records.append({
                    "Year": year,
                    "Month": current_month,
                    "Month_Num": MONTHS.index(current_month) + 1,
                    "Quarter": qmap[current_month],
                    "Half": hmap[current_month],
                    "Product": product,
                    "Type": c1,
                    "Value": pd.to_numeric(row.iloc[j], errors="coerce")
                })

    if not records:
        return None

    df = pd.DataFrame(records).pivot_table(
        index=["Year", "Month", "Month_Num", "Quarter", "Half", "Product"],
        columns="Type",
        values="Value",
        aggfunc="first"
    ).reset_index()

    df.columns.name = None

    for col in ["Target", "Actual"]:
        if col not in df:
            df[col] = np.nan
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df.sort_values(["Year", "Month_Num", "Product"]).reset_index(drop=True)


# =========================================================
# 6. GENERAL CALCULATIONS
# =========================================================

def total(series):
    return series.sum(min_count=1) if series is not None else np.nan


def metrics(df):
    out = df.copy()
    out["Variance"] = out["Actual"] - out["Target"]
    out["Remaining"] = out["Target"] - out["Actual"]
    out["Achievement %"] = np.where(
        out["Target"].notna() & (out["Target"] > 0) & out["Actual"].notna(),
        out["Actual"] / out["Target"] * 100,
        np.nan
    )
    return out


def summary(df, groups):
    if df.empty:
        return pd.DataFrame(
            columns=groups + ["Target", "Actual", "Variance", "Remaining", "Achievement %"]
        )
    grouped = df.groupby(groups, as_index=False, sort=False).agg(
        Target=("Target", lambda s: s.sum(min_count=1)),
        Actual=("Actual", lambda s: s.sum(min_count=1))
    )
    return metrics(grouped)


def num(v):
    return "—" if pd.isna(v) else f"{v:,.2f}"


def pct(v):
    return "—" if pd.isna(v) else f"{v:.1f}%"


def status_color(rate):
    """لون حالة الإنجاز: أخضر >= 100 ، كهرماني 80-99 ، أحمر < 80"""
    if pd.isna(rate):
        return C["muted"]
    if rate >= 100:
        return C["green"]
    if rate >= 80:
        return C["amber"]
    return C["red"]


def find_holiday_months(df):
    """الأشهر التي لا توجد فيها مبيعات فعلية وتقع قبل آخر شهر فيه مبيعات (إجازة)."""
    if df is None or df.empty:
        return set()
    m = summary(df, ["Month_Num", "Month"])
    with_sales = m[m["Actual"].fillna(0) > 0]
    if with_sales.empty:
        return set()
    last = with_sales["Month_Num"].max()
    gap = m[(m["Month_Num"] < last) & (m["Actual"].fillna(0) <= 0)]
    return set(gap["Month"].tolist())


def style_table(df):
    """تنسيق الجداول التحليلية: أرقام + تلوين الإنجاز والفرق."""
    fmt = {
        "Target": "{:,.2f}", "Actual": "{:,.2f}", "Variance": "{:,.2f}",
        "Remaining": "{:,.2f}", "Achievement %": "{:.1f}%",
    }
    fmt = {k: v for k, v in fmt.items() if k in df.columns}
    styler = df.style.format(fmt, na_rep="—")
    apply_fn = styler.map if hasattr(styler, "map") else styler.applymap

    def achievement_color(v):
        if pd.isna(v):
            return ""
        return f"color:{status_color(v)}; font-weight:700"

    def variance_color(v):
        if pd.isna(v):
            return ""
        return f"color:{C['green'] if v >= 0 else C['red']}; font-weight:700"

    if "Achievement %" in df.columns:
        styler = apply_fn(achievement_color, subset=["Achievement %"])
    if "Variance" in df.columns:
        styler = apply_fn(variance_color, subset=["Variance"])
    return styler


# =========================================================
# 7. CHARTS
# =========================================================

def donut_html(actual, target, product):
    """دائرة إنجاز SVG ثابتة التموضع لا تتبعثر عند تحويل الصفحة إلى صورة."""
    valid = pd.notna(actual) and pd.notna(target) and target > 0
    rate = actual / target * 100 if valid else 0.0
    clamped = max(0.0, min(rate, 100.0))
    label = f"{rate:.1f}%" if valid else "N/A"
    label_color = status_color(rate) if valid else C["muted"]
    ring_color = PCOLORS[product]

    r = 35
    circ = 2 * np.pi * r
    dash = circ * (clamped / 100.0)

    svg = (
        f'<svg viewBox="0 0 88 88" width="86" height="86" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="44" cy="44" r="{r}" fill="none" stroke="{C["gray"]}" stroke-width="9"/>'
        f'<circle cx="44" cy="44" r="{r}" fill="none" stroke="{ring_color}" stroke-width="9" '
        f'stroke-dasharray="{dash:.2f} {circ:.2f}" stroke-linecap="round" '
        f'transform="rotate(-90 44 44)"/>'
        f'<text x="44" y="39" text-anchor="middle" font-family="Tahoma, Arial, sans-serif" '
        f'font-size="11" font-weight="700" fill="{C["muted"]}">{product}</text>'
        f'<text x="44" y="54" text-anchor="middle" font-family="Tahoma, Arial, sans-serif" '
        f'font-size="13" font-weight="800" fill="{label_color}">{label}</text>'
        f'</svg>'
    )

    return (
        f'<div class="dn" title="{product}: {label}">'
        f'{svg}'
        f'<div class="dn-sub">{num(actual)} / {num(target)}</div>'
        f'</div>'
    )


def qty_boxes_html(values):
    """5 مربعات: كراتين كل منتج (من شيت Data) + إجمالي الكراتين للشهر."""
    values = values or {}

    def qnum(v):
        return "—" if pd.isna(v) else f"{v:,.0f}"

    present = [values.get(p, np.nan) for p in PRODUCTS]
    present = [v for v in present if pd.notna(v)]
    total_qty = sum(present) if present else np.nan

    boxes = []
    for product in PRODUCTS:
        val = values.get(product, np.nan)
        boxes.append(
            f'<div class="qty-box" style="--c:{PCOLORS[product]}">'
            f'<div class="qty-name">{product}</div>'
            f'<div class="qty-val">{qnum(val)}</div>'
            f'</div>'
        )
    boxes.append(
        f'<div class="qty-box qty-total" style="--c:{C["teal"]}">'
        f'<div class="qty-name">{t["qty_total"]}</div>'
        f'<div class="qty-val">{qnum(total_qty)}</div>'
        f'</div>'
    )
    return f'<div class="qty-grid">{"".join(boxes)}</div>'


def total_bar_chart(period_label, actual, target, height=235):
    fig = go.Figure()

    fig.add_bar(
        x=[period_label], y=[target if pd.notna(target) else 0],
        name=t["target"], marker_color=C["target"],
        text=[num(target)], textposition="auto", textfont=dict(size=11, color="white")
    )

    fig.add_bar(
        x=[period_label], y=[actual if pd.notna(actual) else 0],
        name=t["actual"], marker_color=C["actual"],
        text=[num(actual)], textposition="auto", textfont=dict(size=11, color="white")
    )

    fig.update_layout(
        barmode="group", height=height, margin=dict(l=6, r=6, t=24, b=6),
        plot_bgcolor="white", paper_bgcolor="white", font=dict(color=C["text"], size=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=9.5)),
        xaxis=dict(showgrid=False), yaxis=dict(rangemode="tozero", gridcolor=C["gray"]),
        bargap=0.28, bargroupgap=0.10
    )

    return fig


def monthly_chart(month_df, holidays=()):
    base = pd.DataFrame({"Month": MONTHS}).merge(
        month_df[["Month", "Target", "Actual"]], on="Month", how="left"
    )

    fig = go.Figure()

    fig.add_bar(
        x=base.Month, y=base.Target, name=t["target"], marker_color=C["target"],
        text=base.Target.map(lambda v: "" if pd.isna(v) else f"{v:.2f}"),
        textposition="inside", textfont=dict(color="white", size=10)
    )

    fig.add_bar(
        x=base.Month, y=base.Actual, name=t["actual"], marker_color=C["actual"],
        text=base.Actual.map(lambda v: "" if pd.isna(v) else f"{v:.2f}"),
        textposition="inside", textfont=dict(color="white", size=10)
    )

    # نسبة الإنجاز الشهرية (فعلي ÷ مستهدف) فوق كل شهر، بلون حالة الإنجاز
    for _, r in base.iterrows():
        tgt, act = r["Target"], r["Actual"]
        if pd.notna(tgt) and tgt > 0 and pd.notna(act) and act > 0:
            rate = act / tgt * 100
            col = status_color(rate)
            fig.add_annotation(
                x=r["Month"], y=max(tgt, act), text=f"<b>{rate:.0f}%</b>",
                showarrow=False, yshift=15,
                font=dict(size=10.5, color=col),
                bgcolor="white", bordercolor=col, borderwidth=1.2, borderpad=2
            )

    for m in holidays:
        row = base[base.Month == m]
        y_val = float(row.Target.iloc[0]) if not row.empty and pd.notna(row.Target.iloc[0]) else 0.0
        fig.add_annotation(
            x=m, y=y_val, text=f"🏖️ {t['holiday']}", showarrow=False, yshift=16,
            font=dict(size=11, color="#92400E"),
            bgcolor="#FEF3C7", bordercolor=C["orange"], borderwidth=1, borderpad=3
        )

    fig.update_layout(
        barmode="group", height=300, margin=dict(l=12, r=12, t=34, b=8),
        plot_bgcolor="white", paper_bgcolor="white", font=dict(color=C["text"], size=11),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=False),
        yaxis=dict(
            rangemode="tozero", gridcolor=C["gray"],
            range=[0, float(np.nanmax(base[["Target", "Actual"]].to_numpy(dtype=float))) * 1.22]
            if base[["Target", "Actual"]].notna().to_numpy().any() else None
        ),
        bargap=.22, bargroupgap=.08
    )

    return fig


# =========================================================
# 8. RENDER PANEL WITH INTEGRATED SELECTOR IN HEADER
# =========================================================

ANALYSIS_EXTRA_CSS = """
#stage { position:absolute; left:-12000px; top:0; width:760px; }
#wrap { padding:0; }
.sec { font-weight:800; color:#0B2545; font-size:13px; margin:14px 0 6px; padding-inline-start:8px; border-inline-start:4px solid #0E9F8E; }
.row2 { display:grid; grid-template-columns:1fr 1.25fr; gap:10px; align-items:center; }
.dn-grid { display:grid; grid-template-columns:repeat(2, 1fr); gap:8px; }
.dn { text-align:center; }
.dn svg { display:block; margin:0 auto; }
.dn-sub { font-size:11px; color:#52637A; font-weight:700; direction:ltr; margin-top:2px; }
.qty-grid { display:grid; grid-template-columns:repeat(5, 1fr); gap:6px; }
.qty-box { border:1px solid #D9E2EC; border-top:4px solid var(--c); border-radius:10px; text-align:center; padding:6px 2px; }
.qty-name { font-size:11px; font-weight:700; color:#52637A; }
.qty-val { font-size:18px; font-weight:800; color:#0B2545; direction:ltr; }
.qty-unit { font-size:10px; color:#7A8AA0; }
.qty-box.qty-total { background:#0B2545; border-color:#0B2545; }
.qty-box.qty-total .qty-name, .qty-box.qty-total .qty-val, .qty-box.qty-total .qty-unit { color:#FFFFFF; }
.atbl td, .atbl th { font-size:11.5px; padding:6px 4px; }
.atbl td:first-child { text-align:right; font-weight:800; color:#0B2545; }
"""


def svg_target_actual(label, target, actual):
    """رسم أعمدة ثابت (SVG) للمستهدف مقابل الفعلي — لا يعتمد على Plotly ولا على DOM الصفحة."""
    t_v = 0 if pd.isna(target) else float(target)
    a_v = 0 if pd.isna(actual) else float(actual)
    mx = max(t_v, a_v, 1e-9) * 1.18
    base, hmax = 170, 140

    def bar(x, v, color, name):
        h = max(2.0, v / mx * hmax)
        return (
            f'<rect x="{x}" y="{base - h:.1f}" width="62" height="{h:.1f}" rx="4" fill="{color}"/>'
            f'<text x="{x + 31}" y="{base - h - 6:.1f}" text-anchor="middle" font-size="13" font-weight="800" '
            f'font-family="Tahoma, Arial, sans-serif" fill="#0B2545">{num(v)}</text>'
            f'<text x="{x + 31}" y="{base + 16}" text-anchor="middle" font-size="11" font-weight="700" '
            f'font-family="Tahoma, Arial, sans-serif" fill="#52637A">{name}</text>'
        )

    return (
        '<svg viewBox="0 0 280 214" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="20" y1="{base}" x2="260" y2="{base}" stroke="#CBD5E1" stroke-width="1.5"/>'
        + bar(55, t_v, "#334E68", t["sheet_target"])
        + bar(165, a_v, "#0E9F8E", t["sheet_actual"])
        + f'<text x="140" y="208" text-anchor="middle" font-size="12" font-weight="800" '
          f'font-family="Tahoma, Arial, sans-serif" fill="#0B2545">{html.escape(str(label))}</text>'
        '</svg>'
    )


def analysis_sheet_html(period_title, period_label, year_value, target, actual, donut_cells, qty_html, areas, file_name):
    """ورقة تحليل الفترة (ثابتة 760px) تُلتقط كصورة PNG: مؤشرات + رسم + دوائر + كراتين + مناطق."""
    esc = html.escape
    variance = actual - target if pd.notna(actual) and pd.notna(target) else np.nan
    rate = actual / target * 100 if pd.notna(actual) and pd.notna(target) and target > 0 else np.nan
    rate_color = status_color(rate)
    var_color = C["green"] if pd.notna(variance) and variance >= 0 else C["red"]

    area_html = ""
    if areas is not None and not areas.empty:
        total_c = areas["Cartons"].sum()
        rows = []
        for r in areas.itertuples():
            c = 0 if pd.isna(r.Cartons) else r.Cartons
            share = (c / total_c * 100) if total_c else 0
            prod_cells = "".join(
                f'<td class="n">{"—" if pd.isna(getattr(r, p)) else f"{getattr(r, p):,.0f}"}</td>' for p in PRODUCTS
            )
            rows.append(
                f'<tr><td>{esc(str(r.Area))}</td><td class="n">{c:,.0f}</td><td class="n">{share:.1f}%</td>'
                f'{prod_cells}<td class="n">{"—" if pd.isna(r.Amount) else f"{r.Amount:,.2f}"}</td>'
                f'<td class="n">{int(r.Customers):,}</td></tr>'
            )
        prod_tot = "".join(
            f'<td class="n">{areas[p].sum(min_count=1):,.0f}</td>' if areas[p].notna().any() else '<td class="n">—</td>'
            for p in PRODUCTS
        )
        rows.append(
            f'<tr class="tot"><td>{t["total"]}</td><td class="n">{total_c:,.0f}</td><td class="n">100%</td>{prod_tot}'
            f'<td class="n">{areas["Amount"].sum():,.2f}</td><td class="n">{int(areas["Customers"].sum()):,}</td></tr>'
        )
        head = "".join(
            f"<th>{h}</th>" for h in [t["area_label"], t["th_cartons"], t["share"]] + list(PRODUCTS) + [t["th_sales"], t["customers"]]
        )
        area_html = (
            f'<div class="sec">📍 {t["area_title"]} · {esc(str(period_label))}</div>'
            f'<table class="atbl"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'
        )

    issued = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%d %H:%M")
    js = (
        STATEMENT_JS
        .replace("__LABEL__", json.dumps(t["sheet_dl"]))
        .replace("__BUSY__", json.dumps("⏳ جارٍ إنشاء الصورة..."))
        .replace("__DONE__", json.dumps("✅ تم تحميل الصورة"))
        .replace("__FAIL__", json.dumps("⚠️ تعذّر إنشاء الصورة"))
        .replace("__FILE__", json.dumps(file_name))
    )
    return (
        "<!doctype html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<style>{STATEMENT_CSS}{ANALYSIS_EXTRA_CSS}</style></head><body>"
        "<div id='stage'><div id='sheet'>"
        "<div class='lh'>"
        f"<div class='ar'>{esc(COMPANY_AR)}</div>"
        f"<img alt='logo' src='data:image/png;base64,{LOGO_B64}'>"
        f"<div class='en'>{esc(COMPANY_EN)}</div></div>"
        f"<div class='title'><b>{esc(str(period_title))} · {esc(str(period_label))} {year_value}</b>"
        f"<span>{t['sheet_issued']}: {issued}</span></div>"
        "<div class='kpis'>"
        f"<div class='kpi'><div class='l'>{t['sheet_target']}</div><div class='v'>{num(target)}</div></div>"
        f"<div class='kpi'><div class='l'>{t['sheet_actual']}</div><div class='v'>{num(actual)}</div></div>"
        f"<div class='kpi' style='border-top-color:{rate_color}'><div class='l'>{t['sheet_rate']}</div>"
        f"<div class='v' style='color:{rate_color}'>{pct(rate)}</div></div>"
        f"<div class='kpi' style='border-top-color:{var_color}'><div class='l'>{t['sheet_var']}</div>"
        f"<div class='v' style='color:{var_color}'>{num(variance)}</div></div>"
        "</div>"
        f"<div class='sec'>📊 {t['total_chart']} · {t['product_perf']}</div>"
        f"<div class='row2'><div>{svg_target_actual(period_label, target, actual)}</div>"
        f"<div class='dn-grid'>{donut_cells}</div></div>"
        f"<div class='sec'>📦 {t['qty_title']} · {esc(str(period_label))}</div>{qty_html}"
        f"{area_html}"
        f"<div class='foot'><span>{t['sheet_note']}</span>"
        f"<span>{esc(COMPANY_EN)}</span></div>"
        "</div></div>"
        "<div id='wrap'><button id='dl'></button></div>"
        f"<script>{js}</script></body></html>"
    )


_SLOTS = {}  # حاويات تُملأ لاحقاً (إجمالي المبيعات اليومية داخل تحليل الشهر)


def render_panel_with_selector(title, options, default_idx, year_df, filter_col, key, icon="📊"):
    mode = "شهري"
    months_in = None
    sel_key = key
    is_month_panel = filter_col == "Month"

    with st.container(key=f"card_{key}"):
        if filter_col == "Month":
            mode = st.radio(
                "نوع الفترة",
                ["شهري", "ربع سنوي", "نصف سنوي", "سنوي"],
                horizontal=True,
                key="period_mode",
                format_func=lambda v: {"شهري": t["p_monthly"], "ربع سنوي": t["p_quarterly"],
                                       "نصف سنوي": t["p_half"], "سنوي": t["p_yearly"]}[v],
                label_visibility="collapsed",
            )
            if mode == "ربع سنوي":
                options, filter_col, default_idx, sel_key = ["Q1", "Q2", "Q3", "Q4"], "Quarter", 2, f"{key}_q"
                title, icon = t["quarter"], "🗓️"
            elif mode == "نصف سنوي":
                options, filter_col, default_idx, sel_key = ["H1", "H2"], "Half", 1, f"{key}_h"
                title, icon = t["half"], "📆"
            elif mode == "سنوي":
                options, filter_col, default_idx, sel_key = [str(year)], None, 0, f"{key}_y"
                title, icon = t["year_analysis"], "📈"
        current_val = st.session_state.get(sel_key, options[default_idx])

        # شريط العنوان الأزرق (الصف فقط) + القائمة المنسدلة
        with st.container(key=f"hdr_{key}"):
            h_col, s_col = st.columns([2.5, 1], gap="small")
            with h_col:
                st.markdown(
                    f'<div style="color:white; font-weight:750; font-size:0.95rem; padding:2px 4px;">{icon} {title}</div>',
                    unsafe_allow_html=True
                )
            with s_col:
                if mode == "سنوي":
                    selected_val = options[0]
                    st.markdown(
                        f'<div style="color:white;font-weight:700;text-align:center;padding:6px 0">{selected_val}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    selected_val = st.selectbox(
                        title,
                        options,
                        index=options.index(current_val) if current_val in options else default_idx,
                        key=sel_key,
                        label_visibility="collapsed"
                    )

        if mode == "سنوي":
            sub_data = year_df
            months_in = list(range(1, 13))
        elif filter_col == "Quarter" and mode == "ربع سنوي":
            q = int(selected_val[1])
            months_in = list(range(3 * q - 2, 3 * q + 1))
            sub_data = year_df[year_df[filter_col] == selected_val]
        elif filter_col == "Half" and mode == "نصف سنوي":
            months_in = list(range(1, 7)) if selected_val == "H1" else list(range(7, 13))
            sub_data = year_df[year_df[filter_col] == selected_val]
        else:
            sub_data = year_df[year_df[filter_col] == selected_val]
            if filter_col == "Month":
                months_in = [MONTHS.index(selected_val) + 1]
        if is_month_panel:
            _SLOTS["months"] = months_in

        # الشهر الممثِّل للفترة (يُستخدم في جدول المبيعات اليومية): آخر شهر فيه فعلي
        ret_val = selected_val
        if is_month_panel and mode != "شهري":
            with_data = sub_data.dropna(subset=["Actual"]) if "Actual" in sub_data.columns else sub_data
            last_n = int(with_data["Month_Num"].max()) if not with_data.empty else months_in[-1]
            ret_val = MONTHS[last_n - 1]

        if sub_data.empty:
            st.info(t["no_data"])
            return ret_val

        img_slot = st.container() if is_month_panel else None

        if filter_col == "Month" and selected_val in HOLIDAY_MONTHS:
            st.markdown(
                f'<div class="holiday-badge">🏖️ ({t["holiday"]}) — {t["holiday_note"]} '
                f'{MONTH_AR[selected_val] if lang == "ar" else selected_val}</div>',
                unsafe_allow_html=True
            )

        target = total(sub_data.Target)
        actual = total(sub_data.Actual)
        variance = actual - target if pd.notna(actual) and pd.notna(target) else np.nan
        rate = actual / target * 100 if pd.notna(actual) and pd.notna(target) and target > 0 else np.nan

        a, b, c, d = st.columns(4)
        a.metric(t["variance"], num(variance))
        b.metric(t["achievement"], pct(rate))
        c.metric(t["actual"], num(actual))
        d.metric(t["target"], num(target))

        bar_col, donuts_col = st.columns([1, 1.4], gap="small")

        with bar_col:
            st.caption(f"📊 {t['total_chart']}")
            st.plotly_chart(
                total_bar_chart(selected_val, actual, target, height=238),
                use_container_width=True,
                config={"displayModeBar": False, "staticPlot": True},
                key=f"{key}_bar"
            )

        with donuts_col:
            st.caption(f"🎯 {t['product_perf']} · {selected_val}")
            cells = "".join(
                donut_html(
                    total(sub_data[sub_data.Product == product].Actual),
                    total(sub_data[sub_data.Product == product].Target),
                    product
                )
                for product in PRODUCTS
            )
            st.markdown(f'<div class="dn-grid">{cells}</div>', unsafe_allow_html=True)

        # مربعات الكميات بالكرتون (تتبع الشهر المختار) — في بانل تحليل الشهر فقط
        if is_month_panel:
            st.caption(f"📦 {t['qty_title']} · {selected_val}")
            qty = period_cartons(year, months_in)
            if qty is None and carton_error:
                st.caption(f"⚠️ {carton_error}")
            st.markdown(qty_boxes_html(qty), unsafe_allow_html=True)

            # إجمالي المبيعات اليومية (يُملأ لاحقاً من جدول المبيعات اليومية) — أعلى المبيعات حسب المنطقة
            _SLOTS["totals"] = st.container()

            # المبيعات حسب المنطقة (العمود H) لنفس الشهر — مع خيارات إظهار/إخفاء
            st.caption(f"📍 {t['area_title']} · {selected_val}")
            areas_df = month_areas(year, months_in)
            if areas_df is not None and not areas_df.empty:
                all_areas = areas_df["Area"].tolist()
                picked_areas = st.multiselect(
                    t["area_pick"],
                    all_areas,
                    default=all_areas,
                    key=f"area_pick_{selected_val}",
                )
                shown = areas_df[areas_df["Area"].isin(picked_areas)].copy()

                # مربعات تفاعلية: الضغط على منتج يعرض توزيعه على المناطق المختارة
                if not shown.empty:
                    st.caption(f"📦 {t['area_boxes']}")
                    components.html(area_products_interactive(shown), height=170, scrolling=False)

                show_prods = True
                shown = shown.sort_values("Cartons", ascending=False, na_position="last").reset_index(drop=True)
                month_total_c = areas_df["Cartons"].sum()
                if shown.empty:
                    st.info(t["area_none"])
                else:
                    st.caption(
                        t["area_shown"].format(
                            c=f"{shown['Cartons'].sum():,.0f}", tc=f"{month_total_c:,.0f}",
                            amt=num(shown["Amount"].sum()), n=len(shown), m=len(all_areas),
                        )
                    )
                    components.html(
                        area_cards_interactive(
                            shown, month_total_c, area_details(year, months_in), area_product_details(year, months_in)
                        ),
                        height=240 * len(shown),
                        scrolling=False,
                    )
            else:
                st.markdown(area_cards_html(areas_df), unsafe_allow_html=True)

            # تدقيق: مجموع كراتين المنتجات مقابل عمود الكمية الإجمالية
            mism = carton_mismatch(year, months_in)
            if mism is not None and not mism.empty:
                with st.expander(t["audit_title"].format(n=f"{len(mism):,}")):
                    st.caption(t["audit_note"])
                    st.dataframe(mism, use_container_width=True, hide_index=True, height=min(360, 35 * (len(mism) + 1) + 3))

        # زر تنزيل التحليل كصورة: ورقة مستقلة ثابتة التخطيط (لا تلتقط عناصر الصفحة الحية)
        if is_month_panel and img_slot is not None:
            sel_areas = st.session_state.get(f"area_pick_{selected_val}")
            if areas_df is not None and not areas_df.empty:
                img_areas = areas_df if sel_areas is None else areas_df[areas_df["Area"].isin(sel_areas)]
                img_areas = img_areas.sort_values("Cartons", ascending=False, na_position="last")
            else:
                img_areas = None
            with img_slot:
                components.html(
                    analysis_sheet_html(
                        title, selected_val, year, target, actual, cells, qty_boxes_html(qty),
                        img_areas, f"Analysis_{selected_val}_{year}.png",
                    ),
                    height=54,
                )

    return ret_val


# =========================================================
# 9. DAILY DATA - CORRECTED VERSION
# =========================================================

def clean_column_name(value):
    return str(value).replace("\n", " ").strip().lower()


def find_column(df, possible_names):
    normalized = {clean_column_name(col): col for col in df.columns}
    for name in possible_names:
        key = clean_column_name(name)
        if key in normalized:
            return normalized[key]
    return None


def parse_excel_date(series):
    # تواريخ إكسل الحقيقية تأتي جاهزة كـ datetime: نستخدمها كما هي دون إعادة تفسير
    if pd.api.types.is_datetime64_any_dtype(series):
        return pd.to_datetime(series, errors="coerce")

    result = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    numeric = pd.to_numeric(series, errors="coerce")
    numeric_mask = numeric.notna() & (numeric > 20000) & (numeric < 80000)

    if numeric_mask.any():
        result.loc[numeric_mask] = pd.to_datetime(
            numeric.loc[numeric_mask], unit="D", origin="1899-12-30", errors="coerce"
        )

    text_mask = series.notna() & ~numeric_mask
    if text_mask.any():
        result.loc[text_mask] = pd.to_datetime(
            series.loc[text_mask].astype(str).str.strip(), errors="coerce", dayfirst=True
        )

    return result


def clean_numeric(series):
    return pd.to_numeric(
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("SAR", "", regex=False)
        .str.replace("SR", "", regex=False)
        .str.strip()
        .replace({"": np.nan, "nan": np.nan, "None": np.nan}),
        errors="coerce"
    )


SHUKRAN_LAST_ROW = 290  # آخر صف في جدول العملاء الجانبي (Excel)
SHUKRAN_COL_IDX = 35   # العمود AJ (كود شكران)
SHUKRAN_CUST_IDX = 31  # العمود AF (رقم العميل في الجدول الجانبي)


def normalize_pay_type(v):
    """العمود E: Cash -> نقد ، Credit -> آجل."""
    t = str(v).strip().lower() if pd.notna(v) else ""
    if t.startswith("cash") or "نقد" in t:
        return "نقد"
    if t.startswith("credit") or "آجل" in t or "اجل" in t or "أجل" in t:
        return "آجل"
    return "غير محدد"


def paid_flag(v):
    """العمود B: أي قيمة غير فارغة/غير صفرية في صف الفاتورة تعني أنها سُدّدت."""
    if pd.isna(v):
        return False
    t = str(v).strip().lower()
    if t in ("", "nan", "<na>", "none", "0", "0.0", "-", "false", "no", "لا"):
        return False
    return True


def daily_data_from_sheet(sheets):
    sheet_name = next(
        (name for name in sheets if clean_column_name(name) in ["data", "بيانات"]),
        None
    )
    if sheet_name is None:
        return None, "لم يتم العثور على شيت Data."

    df = sheets[sheet_name].copy()
    if df.empty:
        return None, "شيت Data فارغ."

    date_col = find_column(df, ["Date", "التاريخ"])
    amount_col = find_column(df, ["Amount", "المبلغ"])
    quantity_col = find_column(df, ["Total Quantities", "Total Quantities ", "اجمالي الكميه", "إجمالي الكمية"])
    customer_no_col = find_column(df, ["Customer - No", "Customer-No", "رقم العميل"])
    customer_name_col = find_column(df, ["Customer - name", "Customer - Name", "اسم العميل"])
    invoice_col = find_column(df, ["Invoice No", "Invoice", "رقم الفاتورة"])

    missing = []
    if date_col is None: missing.append("Date")
    if amount_col is None: missing.append("Amount")
    if quantity_col is None: missing.append("Total Quantities")
    if customer_no_col is None: missing.append("Customer - No")

    if missing:
        return None, "الأعمدة التالية غير موجودة في شيت Data: " + ", ".join(missing)

    res = pd.DataFrame(index=df.index)
    res["Parsed_Date"] = parse_excel_date(df[date_col])
    # قيمة الفاتورة = العمود D (حسب ترتيب الشيت الحالي)، وإلا العمود المسمّى Amount
    res["Amount"] = clean_numeric(df.iloc[:, 3] if df.shape[1] > 3 else df[amount_col])
    res["Total_I"] = clean_numeric(df[quantity_col])
    res["Customer_No"] = df[customer_no_col].astype("string").str.strip()
    res["Customer_Name"] = df[customer_name_col].astype("string").str.strip() if customer_name_col else pd.NA
    # كود شكران: جدول العملاء الجانبي في الشيت (AF = رقم العميل، AJ = كود شكران)
    # مستقل عن صفوف الفواتير، فنبني قاموساً رقم العميل -> الكود ثم نربطه بالعميل
    res["Shukran_Code"] = pd.NA
    if df.shape[1] > SHUKRAN_COL_IDX:
        sk_code_col = next(
            (c for c in df.columns if "shukran" in str(c).lower()), df.columns[SHUKRAN_COL_IDX]
        )
        sk_no_col = df.columns[SHUKRAN_CUST_IDX]

        def _clean_id(series):
            out = series.astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
            return out.replace({"": pd.NA, "nan": pd.NA, "<NA>": pd.NA, "None": pd.NA})

        sk_tbl = pd.DataFrame({"no": _clean_id(df[sk_no_col]), "code": _clean_id(df[sk_code_col])}).dropna()
        sk_tbl = sk_tbl[sk_tbl["code"] != "0"].drop_duplicates("no", keep="first")
        code_map = dict(zip(sk_tbl["no"], sk_tbl["code"]))
        res["Shukran_Code"] = _clean_id(df[customer_no_col]).map(code_map).astype("string")
    res["Invoice_No"] = df[invoice_col].astype("string").str.strip() if invoice_col else pd.NA

    # E = نوع الفاتورة (Cash/Credit)
    # العمود نفسه يُكتشف بالعنوان (Cash/Credit) حتى لو تغيّر موضعه في الشيت
    type_col = next(
        (c for c in df.columns
         if "cash" in str(c).lower() and "credit" in str(c).lower()),
        None,
    ) or find_column(df, ["Payment Type", "Pay Type", "نوع الفاتورة", "نوع الدفع"])
    if type_col is None and invoice_col is not None:
        pos = list(df.columns).index(invoice_col) + 1
        type_col = df.columns[pos] if pos < df.shape[1] else None
    res["Pay_Type"] = df[type_col].map(normalize_pay_type) if type_col is not None else "غير محدد"
    # عمود السداد (A) = المبلغ المسدّد في نفس صف الفاتورة (قد يكون جزءاً من المبلغ)
    pay_series = df.iloc[:, 0]
    res["Paid_Flag"] = pay_series.map(paid_flag)
    res["Paid_Amt"] = clean_numeric(pay_series).fillna(0.0)

    res = res.dropna(subset=["Parsed_Date"]).copy()

    has_amount = res["Amount"].notna() & (res["Amount"] != 0)
    has_quantity = res["Total_I"].notna() & (res["Total_I"] != 0)
    res = res[has_amount | has_quantity].copy()

    res["Customer_No"] = res["Customer_No"].replace({"": pd.NA, "nan": pd.NA, "<NA>": pd.NA})
    res["Date_Only"] = res["Parsed_Date"].dt.date
    res["Year"] = res["Parsed_Date"].dt.year
    res["Month_Num"] = res["Parsed_Date"].dt.month
    res["Month"] = res["Parsed_Date"].dt.strftime("%b")

    return res.reset_index(drop=True), None


# أعمدة الكراتين في شيت Data (بترقيم الأعمدة من 0: A=0 ... L=11):
# كتلة المنتجات = L..S فقط (8 أعمدة تلي عمود التاريخ K مباشرة):
# Min = L,M | Syn = N | DEO = O,P | (Q فاصل) | Fluids = R,S
CARTON_COLS = {"Min": [11, 12], "Syn": [13], "DEO": [14, 15], "Fluids": [17, 18]}
CARTON_BLOCK_WIDTH = 8  # عدد أعمدة كتلة المنتجات بعد التاريخ (L..S)


# أسماء بديلة للمناطق (فارغ: كل قيمة في العمود H منطقة مستقلة، و T منطقة قائمة بذاتها)
AREA_ALIASES = {}


CARTON_COL_LETTERS = {}
CARTON_COL_HEADERS = {}


def _col_letter(i):
    s_ = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s_ = chr(65 + r) + s_
    return s_


_HDR_ALIASES = {"Min": ("min",), "Syn": ("syn",), "DEO": ("deo", "hdmo"), "Fluids": ("fluids", "fluid")}


def _hdr_is(col, product):
    """هل عنوان العمود يخص المنتج؟ يقبل Min أو Min(24×1) أو HDMO(6×5L) ..."""
    h = _base_header(col)
    return any(re.match(rf"^{a}(?![a-z])", h) for a in _HDR_ALIASES.get(product, (product.lower(),)))


def _base_header(name):
    """اسم العمود بدون لاحقة التكرار التي يضيفها pandas (Min.1 -> min)."""
    return re.sub(r"\.\d+$", "", str(name).strip()).lower()


def product_cartons_from_sheet(sheets):
    """كراتين كل منتج لكل يوم من شيت Data (مجموع أعمدة المنتج)."""
    sheet_name = next(
        (name for name in sheets if clean_column_name(name) in ["data", "بيانات"]),
        None
    )
    if sheet_name is None:
        return None, "لم يتم العثور على شيت Data."

    df = sheets[sheet_name]
    date_col = find_column(df, ["Date", "التاريخ"])
    if date_col is None:
        return None, "عمود Date غير موجود في شيت Data."

    out = pd.DataFrame({"Parsed_Date": parse_excel_date(df[date_col])})

    # المنطقة (العمود H = Area)، وقيمة الفاتورة (D) ورقم العميل، لتحليل المبيعات حسب المنطقة
    area_col = find_column(df, ["Area", "المنطقة"])
    if area_col is None and df.shape[1] > 7:
        area_col = df.columns[7]
    area = df[area_col].astype("string").str.strip() if area_col is not None else pd.Series(pd.NA, index=df.index, dtype="string")
    area = area.replace({"": pd.NA, "nan": pd.NA, "<NA>": pd.NA, "None": pd.NA, "0": pd.NA})
    out["Area"] = area.map(lambda a: AREA_ALIASES.get(str(a).lower(), a) if pd.notna(a) else a)
    out["Amount"] = clean_numeric(df.iloc[:, 3]) if df.shape[1] > 3 else np.nan
    cust_col = find_column(df, ["Customer - No", "Customer-No", "رقم العميل"])
    out["Customer_No"] = (
        df[cust_col].astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
        if cust_col is not None else pd.NA
    )
    q_col = find_column(df, ["Total Quantities", "Total Quantities ", "اجمالي الكميه", "إجمالي الكمية"])
    out["Total_Q"] = clean_numeric(df[q_col]) if q_col is not None else np.nan
    cname_col = find_column(df, ["Customer - name", "Customer - Name", "اسم العميل"])
    out["Customer_Name"] = df[cname_col].astype("string").str.strip() if cname_col is not None else pd.NA
    inv_col = find_column(df, ["Invoice No", "Invoice", "رقم الفاتورة"])
    out["Invoice_No"] = df[inv_col].astype("string").str.strip() if inv_col is not None else pd.NA

    # كتلة أعمدة المنتجات تقع يمين أعمدة (الكمية / التاريخ). نحصر البحث في نافذة تلي آخرها
    # حتى لا تُلتقط أعمدة أخرى تحمل نفس الاسم (مثل جداول جانبية أو أعمدة السداد)
    cols_list = list(df.columns)
    anchors = [cols_list.index(c) for c in (date_col, q_col) if c is not None and c in cols_list]
    window = cols_list[max(anchors) + 1: max(anchors) + 1 + CARTON_BLOCK_WIDTH] if anchors else []

    for product, idxs in CARTON_COLS.items():
        # 1) داخل نافذة ما بعد التاريخ/الكمية (الأدق)
        cols = [c for c in window if _hdr_is(c, product)]
        # 2) حسب الموقع القديم مع التحقق من اسم العنوان
        if not cols:
            cols = [
                df.columns[i] for i in idxs
                if i < len(df.columns) and _hdr_is(df.columns[i], product)
            ]
        # 3) آخر حل: بالاسم في كامل الشيت
        if not cols:
            cols = [c for c in df.columns if _hdr_is(c, product)]

        if cols:
            vals = pd.concat([clean_numeric(df[c]) for c in cols], axis=1)
            out[product] = vals.sum(axis=1, min_count=1)
            for k_, c_ in enumerate(cols[:2]):  # كل عمود على حدة (لعبوات العمولة)
                out[f"{product}__{k_}"] = clean_numeric(df[c_])
                CARTON_COL_LETTERS[f"{product}__{k_}"] = _col_letter(list(df.columns).index(c_))
                CARTON_COL_HEADERS[f"{product}__{k_}"] = str(c_)
        else:
            out[product] = np.nan

    out = out.dropna(subset=["Parsed_Date"]).copy()
    out["Year"] = out["Parsed_Date"].dt.year
    out["Month_Num"] = out["Parsed_Date"].dt.month
    return out.reset_index(drop=True), None


def month_cartons(year_value, month_abbr):
    """كراتين المنتجات المختارة في الشهر المحدد (dict) أو None عند تعذر القراءة."""
    if carton_df is None:
        return None
    month_num = MONTHS.index(month_abbr) + 1
    sub = carton_df[
        (carton_df["Year"] == int(year_value)) & (carton_df["Month_Num"] == month_num)
    ]
    return {
        p: (total(sub[p]) if p in chosen_products else np.nan)
        for p in PRODUCTS
    }


def _shukran_end(df):
    """عدد صفوف الجدول الجانبي (AF/AJ): يمتد تلقائياً مع إضافة عملاء جدد حتى أول فراغ بعد الصف 290."""
    if df.shape[1] <= SHUKRAN_COL_IDX:
        return SHUKRAN_LAST_ROW - 1
    no = df.iloc[:, SHUKRAN_CUST_IDX].astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA})
    cd = df.iloc[:, SHUKRAN_COL_IDX].astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA})
    filled = (no.notna() | cd.notna()).to_numpy()
    end, gap = 0, 0
    for i, f_ in enumerate(filled):
        if f_:
            end, gap = i + 1, 0
        else:
            gap += 1
            if gap >= 2 and i + 1 >= SHUKRAN_LAST_ROW - 1:
                break
    return max(end, SHUKRAN_LAST_ROW - 1)


def shukran_master_from_sheet(sheets):
    """جدول العملاء الجانبي في شيت Data: الاسم (AE) + الرقم (AF) + كود شكران (AJ)."""
    sheet_name = next(
        (n for n in sheets if clean_column_name(n) in ["data", "بيانات"]), None
    )
    if sheet_name is None:
        return pd.DataFrame(columns=["No", "Name", "Code"])
    df = sheets[sheet_name]
    df = df.iloc[:_shukran_end(df)]
    if df.shape[1] <= SHUKRAN_COL_IDX:
        return pd.DataFrame(columns=["No", "Name", "Code"])
    code_col = next((c for c in df.columns if "shukran" in str(c).lower()), df.columns[SHUKRAN_COL_IDX])

    def _clean(series):
        out = series.astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
        return out.replace({"": pd.NA, "nan": pd.NA, "<NA>": pd.NA, "None": pd.NA})

    name_idx = SHUKRAN_CUST_IDX - 1  # العمود AE (اسم العميل)
    m = pd.DataFrame({
        "No": _clean(df.iloc[:, SHUKRAN_CUST_IDX]),
        "Name": _clean(df.iloc[:, name_idx]),
        "Code": _clean(df[code_col]),
    }).dropna(subset=["No", "Code"])
    m = m[m["Code"] != "0"].drop_duplicates("No", keep="first")
    m["Name"] = m["Name"].fillna(m["No"])
    return m.sort_values("Name").reset_index(drop=True)


def period_cartons(year_value, month_nums):
    """كراتين المنتجات المختارة خلال مجموعة أشهر (شهر/ربع/نصف/سنة)."""
    if carton_df is None:
        return None
    sub = carton_df[
        (carton_df["Year"] == int(year_value)) & (carton_df["Month_Num"].isin(month_nums))
    ]
    return {p: (total(sub[p]) if p in chosen_products else np.nan) for p in PRODUCTS}


def _area_rows(year_value, month_nums):
    sub = carton_df[
        (carton_df["Year"] == int(year_value)) & (carton_df["Month_Num"].isin(month_nums))
    ].copy()
    sub = sub[sub["Area"].notna()]
    prods = [p for p in PRODUCTS if p in chosen_products and p in sub.columns]
    sub["Cartons"] = sub[prods].sum(axis=1, min_count=1) if prods else np.nan
    return sub[(sub["Cartons"].fillna(0) != 0) | (sub["Amount"].fillna(0) != 0)]


def carton_mismatch(year_value, month_nums):
    """صفوف يختلف فيها مجموع كراتين المنتجات عن عمود الكمية الإجمالية (Total Quantities)."""
    if carton_df is None or "Total_Q" not in carton_df.columns:
        return pd.DataFrame()
    sub = carton_df[
        (carton_df["Year"] == int(year_value)) & (carton_df["Month_Num"].isin(month_nums))
    ].copy()
    sub["Sum_Products"] = sub[[p for p in PRODUCTS if p in sub.columns]].sum(axis=1, min_count=1)
    diff = sub["Sum_Products"].fillna(0) - sub["Total_Q"].fillna(0)
    sub = sub[diff.abs() > 0.5].copy()
    sub["Diff"] = diff[sub.index]
    sub["Date"] = sub["Parsed_Date"].dt.strftime("%Y-%m-%d")
    cols = ["Date", "Customer_Name", "Customer_No", "Invoice_No", "Area"] + [
        p for p in PRODUCTS if p in sub.columns
    ] + ["Sum_Products", "Total_Q", "Diff"]
    out = sub[cols].rename(columns={
        "Date": "التاريخ", "Customer_Name": "العميل", "Customer_No": "رقم العميل",
        "Invoice_No": "رقم الفاتورة", "Area": "المنطقة", "Sum_Products": "مجموع المنتجات",
        "Total_Q": "الكمية الإجمالية", "Diff": "الفرق",
    })
    return out.sort_values("الفرق", key=lambda x: x.abs(), ascending=False).reset_index(drop=True)


def area_details(year_value, month_nums):
    """تفاصيل كل منطقة: العملاء (فواتير، كراتين، مبيعات) خلال الفترة."""
    if carton_df is None or "Area" not in carton_df.columns:
        return {}
    sub = _area_rows(year_value, month_nums)
    out = {}
    for area, g in sub.groupby("Area"):
        g = g.copy()
        g["Cust"] = g["Customer_Name"].fillna(g["Customer_No"]).fillna("—").astype(str)
        tbl = (
            g.groupby("Cust", as_index=False)
            .agg(
                Invoices=("Invoice_No", "nunique"),
                Cartons=("Cartons", lambda x: x.sum(min_count=1)),
                Amount=("Amount", lambda x: x.sum(min_count=1)),
            )
            .sort_values("Amount", ascending=False, na_position="last")
            .reset_index(drop=True)
        )
        out[area] = tbl
    return out


def month_areas(year_value, month_nums):
    """مبيعات الفترة مجمّعة حسب المنطقة: كراتين، مبلغ، عدد عملاء (أو None)."""
    if carton_df is None or "Area" not in carton_df.columns:
        return None
    sub = carton_df[
        (carton_df["Year"] == int(year_value)) & (carton_df["Month_Num"].isin(month_nums))
    ].copy()
    sub = sub[sub["Area"].notna()]
    if sub.empty:
        return pd.DataFrame(columns=["Area", "Cartons", "Amount", "Customers"] + list(PRODUCTS))
    prods = [p for p in PRODUCTS if p in chosen_products and p in sub.columns]
    sub["Cartons"] = sub[prods].sum(axis=1, min_count=1) if prods else np.nan
    sub = sub[(sub["Cartons"].fillna(0) != 0) | (sub["Amount"].fillna(0) != 0)]
    if sub.empty:
        return pd.DataFrame(columns=["Area", "Cartons", "Amount", "Customers"] + list(PRODUCTS))
    agg = {
        "Cartons": ("Cartons", lambda x: x.sum(min_count=1)),
        "Amount": ("Amount", lambda x: x.sum(min_count=1)),
        "Customers": ("Customer_No", "nunique"),
    }
    for p in PRODUCTS:
        if p in sub.columns:
            agg[p] = (p, lambda x: x.sum(min_count=1))
    res = (
        sub.groupby("Area", as_index=False)
        .agg(**agg)
        .sort_values(["Cartons", "Amount"], ascending=False, na_position="last")
        .reset_index(drop=True)
    )
    for p in PRODUCTS:
        if p not in res.columns or p not in chosen_products:
            res[p] = np.nan
    return res


AREA_COLORS = ["#0E9F8E", "#1E3A8A", "#F59E0B", "#38BDF8", "#8B5CF6", "#EC4899", "#64748B", "#16A34A"]


def area_products_interactive(shown, height_hint=0):
    """مربعات منتجات المناطق المختارة: الضغط على مربع يعرض توزيعه على المناطق (داخل iframe بلا إعادة تحميل)."""
    esc = html.escape
    d = "rtl" if lang == "ar" else "ltr"
    boxes = []
    for p in PRODUCTS + ["__total__"]:
        col = "Cartons" if p == "__total__" else p
        v = shown[col].sum(min_count=1)
        rows = shown[["Area", col]].copy()
        rows[col] = rows[col].fillna(0)
        rows = rows[rows[col] > 0].sort_values(col, ascending=False)
        boxes.append({
            "k": p,
            "name": t["qty_total"] if p == "__total__" else p,
            "val": None if pd.isna(v) else float(v),
            "color": C["teal"] if p == "__total__" else PCOLORS[p],
            "rows": [[str(a), float(x)] for a, x in zip(rows["Area"], rows[col])],
        })
    payload = json.dumps(boxes, ensure_ascii=False)
    texts = json.dumps({"hint": t["area_pick_hint"], "dist": t["area_dist"]}, ensure_ascii=False)
    return f"""<!doctype html><html dir='{d}'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'><style>
*{{box-sizing:border-box}} body{{margin:0;font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif;color:#0F2540;background:transparent}}
.g{{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;direction:ltr}}
.b{{all:unset;box-sizing:border-box;cursor:pointer;border:1px solid #D9E2EC;border-top:4px solid var(--c);border-radius:10px;text-align:center;padding:8px 2px;background:#fff;
 display:flex;flex-direction:column;gap:2px;justify-content:center;min-height:62px;transition:transform .12s,box-shadow .12s}}
.b:active{{transform:scale(.97)}} .b .n{{font-size:11px;font-weight:700;color:#52637A}} .b .v{{font-size:18px;font-weight:800;color:#0B2545;direction:ltr}}
.b.t{{background:#0B2545;border-color:#0B2545}} .b.t .n,.b.t .v{{color:#fff}}
.b.on{{box-shadow:0 0 0 2px var(--c),0 4px 12px rgba(11,37,69,.18)}}
#p{{margin-top:10px}} .hint{{font-size:12px;color:#7A8AA0;text-align:center;padding:4px}}
.ph{{font-weight:800;font-size:13px;color:#0B2545;margin:2px 0 8px;padding-inline-start:8px;border-inline-start:4px solid var(--c)}}
.r{{display:grid;grid-template-columns:minmax(70px,1.2fr) 3fr auto;gap:8px;align-items:center;margin:6px 0;font-size:13px}}
.r .a{{font-weight:700}} .bar{{height:8px;background:#E2E8F0;border-radius:9px;overflow:hidden}} .bar i{{display:block;height:100%;background:var(--c)}}
.r .q{{font-weight:800;direction:ltr;min-width:44px;text-align:end}} .r small{{color:#7A8AA0;font-weight:600;margin-inline-start:4px}}
</style></head><body><div class='g' id='g'></div><div id='p'></div><script>
var D={payload},T={texts},sel=null;
var g=document.getElementById('g'),p=document.getElementById('p');
function fmt(x){{return x==null?'—':Math.round(x).toLocaleString('en-US');}}
function fit(){{try{{if(window.frameElement)window.frameElement.style.height=(document.body.getBoundingClientRect().height+8)+'px';}}catch(e){{}}}}
function render(){{
  g.innerHTML='';
  D.forEach(function(b,i){{
    var e=document.createElement('button');e.className='b'+(b.k=='__total__'?' t':'')+(sel===i?' on':'');
    e.style.setProperty('--c',b.color);e.innerHTML='<span class="n"></span><span class="v">'+fmt(b.val)+'</span>';
    e.firstChild.textContent=b.name;e.onclick=function(){{sel=(sel===i?null:i);render();}};g.appendChild(e);
  }});
  if(sel===null){{p.innerHTML='<div class="hint"></div>';p.firstChild.textContent='👆 '+T.hint;}}
  else{{
    var b=D[sel],tot=b.val||0,mx=b.rows.length?b.rows[0][1]:1;
    p.style.setProperty('--c',b.color);
    var h='<div class="ph"></div>';p.innerHTML=h;p.firstChild.textContent=T.dist.replace('{{p}}',b.name);
    b.rows.forEach(function(r){{
      var row=document.createElement('div');row.className='r';
      var pc=tot?(r[1]/tot*100):0;
      row.innerHTML='<span class="a"></span><span class="bar"><i style="width:'+(r[1]/mx*100)+'%"></i></span><span class="q">'+fmt(r[1])+'<small>'+pc.toFixed(1)+'%</small></span>';
      row.firstChild.textContent=r[0];p.appendChild(row);
    }});
  }}
  fit();
}}
render();window.addEventListener('load',fit);window.addEventListener('resize',fit);
</script></body></html>"""


def area_product_details(year_value, month_nums):
    """لكل منطقة ولكل منتج: الفواتير (تاريخ، فاتورة، عميل، كراتين) التي يتكوّن منها الرقم."""
    if carton_df is None or "Area" not in carton_df.columns:
        return {}
    sub = _area_rows(year_value, month_nums)
    out = {}
    for area, g in sub.groupby("Area"):
        per = {}
        for p in PRODUCTS:
            if p not in g.columns:
                continue
            x = g[g[p].fillna(0) != 0]
            if x.empty:
                continue
            x = x.assign(
                Cust=x["Customer_Name"].fillna(x["Customer_No"]).fillna("—").astype(str),
                Inv=x["Invoice_No"].fillna("—").astype(str),
                D=x["Parsed_Date"].dt.strftime("%Y-%m-%d"),
            )
            gg = x.groupby(["D", "Inv", "Cust"], as_index=False, sort=True)[p].sum()
            per[p] = [[a, b, c, float(q)] for a, b, c, q in zip(gg["D"], gg["Inv"], gg["Cust"], gg[p])]
        out[area] = per
    return out


def area_cards_interactive(areas, month_total, details, pdetails):
    """بطاقات المناطق (iframe): الضغط على مربع منتج يعرض فواتيره، والضغط على البطاقة يعرض عملاءها."""
    d = "rtl" if lang == "ar" else "ltr"
    base = month_total if month_total else areas["Cartons"].sum()
    mx = areas["Cartons"].max()
    items = []
    for i, r in enumerate(areas.itertuples()):
        tbl = (details or {}).get(r.Area)
        cust = []
        if tbl is not None and not tbl.empty:
            cust = [[str(x.Cust), int(x.Invoices), 0 if pd.isna(x.Cartons) else float(x.Cartons),
                     0 if pd.isna(x.Amount) else float(x.Amount)] for x in tbl.itertuples()]
        c = 0 if pd.isna(r.Cartons) else float(r.Cartons)
        items.append({
            "name": str(r.Area), "c": c, "share": (c / base * 100) if base else 0,
            "w": (c / mx * 100) if mx else 0,
            "amt": None if pd.isna(r.Amount) else float(r.Amount), "cu": int(r.Customers),
            "color": AREA_COLORS[i % len(AREA_COLORS)],
            "prods": {p: (None if pd.isna(getattr(r, p)) else float(getattr(r, p))) for p in PRODUCTS},
            "pd": (pdetails or {}).get(r.Area, {}), "cust": cust,
        })
    cfg = {
        "items": items, "pcolors": PCOLORS,
        "T": {k: t[k] for k in ["share", "sales", "customers", "hint_details", "th_customer", "th_invoices",
                                  "th_cartons", "th_sales", "total", "th_date", "th_invoice", "prod_hint"]},
    }
    payload = json.dumps(cfg, ensure_ascii=False)
    return f"""<!doctype html><html dir='{d}'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'><style>
*{{box-sizing:border-box}} body{{margin:0;font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif;color:#0F2540;background:transparent}}
.row{{background:#fff;border:1px solid #D9E2EC;border-inline-start:4px solid var(--c);border-radius:12px;padding:9px 12px 8px;margin:0 2px 8px;box-shadow:0 2px 8px rgba(11,37,69,.06)}}
.top{{display:flex;justify-content:space-between;align-items:baseline;gap:8px}} .nm{{font-weight:800;color:#0B2545;font-size:.92rem}} .qt{{font-weight:800;color:#0B2545;font-size:1rem;direction:ltr}}
.bar{{height:7px;background:#E2E8F0;border-radius:99px;margin:6px 0 6px;overflow:hidden}} .bar i{{display:block;height:100%;background:var(--c);border-radius:99px}}
.pg{{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:2px 0 6px;direction:ltr}}
.ap{{all:unset;box-sizing:border-box;cursor:pointer;background:#F8FAFC;border:1px solid #D9E2EC;border-top:3px solid var(--pc);border-radius:8px;text-align:center;padding:4px 2px 3px;transition:box-shadow .12s}}
.ap:active{{transform:scale(.97)}} .ap.on{{box-shadow:0 0 0 2px var(--pc);background:#fff}}
.ap span{{display:block;font-size:.62rem;font-weight:700;color:#52637A}} .ap b{{display:block;font-size:.86rem;color:#0B2545}}
.ph{{margin:6px 0 4px;font-size:.74rem;font-weight:800;color:#0B2545;padding-inline-start:7px;border-inline-start:4px solid var(--pc)}}
.meta{{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:.72rem;font-weight:600;color:#52637A}} .meta b{{color:#0B2545}}
.hint{{font-size:.66rem;font-weight:700;color:#0E9F8E;margin-top:5px;cursor:pointer}} .hint.ph0{{color:#7A8AA0;cursor:default;margin:0 0 4px}}
.scroll{{max-height:280px;overflow:auto;border-top:1px dashed #D9E2EC;margin-top:6px;padding-top:6px}}
table{{width:100%;border-collapse:collapse;font-size:.74rem}} th{{background:#0B2545;color:#fff;padding:5px 6px;font-weight:700;position:sticky;top:0}}
td{{padding:5px 6px;border-bottom:1px solid #EDF2F7;text-align:center}} td:first-child,th:first-child{{text-align:start}} tr.tt td{{background:#EAF0F7;font-weight:800;color:#0B2545}}
</style></head><body><div id='root'></div><script>
var CFG={payload},T=CFG.T,openCust={{}},selP={{}};
function fit(){{try{{if(window.frameElement)window.frameElement.style.height=(document.body.getBoundingClientRect().height+10)+'px';}}catch(e){{}}}}
function f0(x){{return x==null?'—':Math.round(x).toLocaleString('en-US');}}
function f2(x){{return x==null?'—':x.toLocaleString('en-US',{{minimumFractionDigits:2,maximumFractionDigits:2}});}}
function esc(s){{var e=document.createElement('div');e.textContent=s;return e.innerHTML;}}
function render(){{
  var h='';
  CFG.items.forEach(function(a,i){{
    var P=['Min','Syn','DEO','Fluids'];
    h+='<div class="row" style="--c:'+a.color+'"><div class="top"><span class="nm">📍 '+esc(a.name)+'</span><span class="qt">'+f0(a.c)+'</span></div>';
    h+='<div class="bar"><i style="width:'+a.w.toFixed(1)+'%"></i></div><div class="pg">';
    P.forEach(function(p){{h+='<button class="ap'+(selP[i]===p?' on':'')+'" style="--pc:'+CFG.pcolors[p]+'" data-i="'+i+'" data-p="'+p+'"><span>'+p+'</span><b>'+f0(a.prods[p])+'</b></button>';}});
    h+='</div>';
    if(selP[i]){{
      var rows=a.pd[selP[i]]||[],tot=0;
      h+='<div class="ph" style="--pc:'+CFG.pcolors[selP[i]]+'">'+selP[i]+' · '+f0(a.prods[selP[i]])+'</div><div class="scroll"><table><thead><tr><th>'+T.th_date+'</th><th>'+T.th_invoice+'</th><th>'+T.th_customer+'</th><th>'+T.th_cartons+'</th></tr></thead><tbody>';
      rows.forEach(function(r){{tot+=r[3];h+='<tr><td>'+esc(r[0])+'</td><td>'+esc(r[1])+'</td><td>'+esc(r[2])+'</td><td>'+f0(r[3])+'</td></tr>';}});
      h+='<tr class="tt"><td colspan="3">'+T.total+'</td><td>'+f0(tot)+'</td></tr></tbody></table></div>';
    }} else h+='<div class="hint ph0">'+T.prod_hint+'</div>';
    h+='<div class="meta"><span>'+T.share+': <b>'+a.share.toFixed(1)+'%</b></span><span>'+T.sales+': <b>'+f2(a.amt)+'</b> SAR</span><span>'+T.customers+': <b>'+a.cu+'</b></span></div>';
    if(a.cust.length){{
      h+='<div class="hint" data-c="'+i+'">'+T.hint_details+(openCust[i]?' ▴':' ▾')+'</div>';
      if(openCust[i]){{
        var ti=0,tc=0,ta=0;h+='<div class="scroll"><table><thead><tr><th>'+T.th_customer+'</th><th>'+T.th_invoices+'</th><th>'+T.th_cartons+'</th><th>'+T.th_sales+'</th></tr></thead><tbody>';
        a.cust.forEach(function(r){{ti+=r[1];tc+=r[2];ta+=r[3];h+='<tr><td>'+esc(r[0])+'</td><td>'+r[1]+'</td><td>'+f0(r[2])+'</td><td>'+f2(r[3])+'</td></tr>';}});
        h+='<tr class="tt"><td>'+T.total+'</td><td>'+ti+'</td><td>'+f0(tc)+'</td><td>'+f2(ta)+'</td></tr></tbody></table></div>';
      }}
    }}
    h+='</div>';
  }});
  document.getElementById('root').innerHTML=h;fit();
}}
document.addEventListener('click',function(e){{
  var b=e.target.closest('.ap');if(b){{var i=b.dataset.i,p=b.dataset.p;selP[i]=(selP[i]===p?null:p);render();return;}}
  var c=e.target.closest('[data-c]');if(c){{var k=c.dataset.c;openCust[k]=!openCust[k];render();}}
}});
render();window.addEventListener('load',fit);window.addEventListener('resize',fit);
</script></body></html>"""


def area_cards_html(areas, month_total=None, show_products=True, details=None):
    """بطاقات المناطق: كراتين + شريط نسبة + تفصيل المنتجات + مبلغ + عدد العملاء."""
    if areas is None or areas.empty:
        return f'<div class="area-meta">{t["area_empty"]}</div>'
    base = month_total if month_total else areas["Cartons"].sum()
    max_c = areas["Cartons"].max()
    rows = []
    for i, r in enumerate(areas.itertuples()):
        color = AREA_COLORS[i % len(AREA_COLORS)]
        c = 0 if pd.isna(r.Cartons) else r.Cartons
        share = (c / base * 100) if base else 0
        width = (c / max_c * 100) if max_c else 0
        amt = "—" if pd.isna(r.Amount) else f"{r.Amount:,.2f}"
        prods = ""
        if show_products:
            cells = "".join(
                f'<div class="ap" style="--c:{PCOLORS[p]}"><span>{p}</span>'
                f'<b>{"—" if pd.isna(getattr(r, p)) else f"{getattr(r, p):,.0f}"}</b></div>'
                for p in PRODUCTS
            )
            prods = f'<div class="area-prods">{cells}</div>'
        det_html = ""
        tbl = (details or {}).get(r.Area)
        if tbl is not None and not tbl.empty:
            trs = "".join(
                f'<tr><td>{html.escape(str(x.Cust))}</td><td>{int(x.Invoices):,}</td>'
                f'<td>{0 if pd.isna(x.Cartons) else x.Cartons:,.0f}</td>'
                f'<td>{0 if pd.isna(x.Amount) else x.Amount:,.2f}</td></tr>'
                for x in tbl.itertuples()
            )
            trs += (
                f'<tr class="tt"><td>{t["total"]}</td><td>{int(tbl["Invoices"].sum()):,}</td>'
                f'<td>{tbl["Cartons"].sum():,.0f}</td><td>{tbl["Amount"].sum():,.2f}</td></tr>'
            )
            det_html = (
                '<div class="area-det"><table class="area-tbl"><thead><tr>'
                f'<th>{t["th_customer"]}</th><th>{t["th_invoices"]}</th><th>{t["th_cartons"]}</th><th>{t["th_sales"]}</th>'
                f'</tr></thead><tbody>{trs}</tbody></table></div>'
            )
        head = (
            f'<div class="area-top"><span class="area-name">📍 {html.escape(str(r.Area))}</span>'
            f'<span class="area-qty">{c:,.0f}</span></div>'
            f'<div class="area-bar"><span style="width:{width:.1f}%"></span></div>'
            f'{prods}'
            f'<div class="area-meta"><span>{t["share"]}: <b>{share:.1f}%</b></span>'
            f'<span>{t["sales"]}: <b>{amt}</b> SAR</span>'
            f'<span>{t["customers"]}: <b>{int(r.Customers):,}</b></span></div>'
        )
        if det_html:
            rows.append(
                f'<details class="area-row" style="--c:{color}"><summary>{head}'
                f'<div class="area-hint">{t["hint_details"]}</div></summary>{det_html}</details>'
            )
        else:
            rows.append(f'<div class="area-row" style="--c:{color}">{head}</div>')
    return f'<div class="area-list">{"".join(rows)}</div>'


# =========================================================
# 9b. CUSTOMER STATEMENT (كشف حساب وفواتير العملاء)
# =========================================================

CREDIT_MAX_DAYS = 30  # أقصى مدة سداد للفاتورة الآجلة (يوم)


def _fifo_paid(inv):
    """المسدّد لكل فاتورة آجلة: مجموع سداد العميل (Paid_Raw) يُخصم من أقدم فاتورة فأحدث."""
    paid = pd.Series(0.0, index=inv.index)
    pool = inv.groupby("Customer_Key")["Paid_Raw"].sum().clip(lower=0.0)
    cred = inv[inv["Pay_Type"].eq("آجل")].sort_values(["Date", "Invoice_Key"])
    for key, g in cred.groupby("Customer_Key", sort=False):
        rem = float(pool.get(key, 0.0))
        for idx, a in zip(g.index, g["Amount"].fillna(0.0)):
            p = min(float(a), rem)
            paid[idx] = p
            rem -= p
    return paid


def build_customer_tables(view, full=None):
    """فواتير العملاء وملخصهم (سحبيات / نقد / آجل / مسدّد / مديونية) من المبيعات المعروضة.
    السداد (العمود A) يُجمع لكل عميل ويُوزَّع على فواتيره الآجلة من الأقدم للأحدث (FIFO).
    `full` = كل المبيعات، لاحتساب السداد على كامل تاريخ العميل حين يُعرض جزء من الفترة فقط."""
    d = view.copy()
    for col in ["Customer_No", "Customer_Name", "Invoice_No"]:
        d[col] = d[col].astype("string").str.strip()
        d[col] = d[col].replace({"": pd.NA, "nan": pd.NA, "<NA>": pd.NA})

    for col in ["Customer_No", "Invoice_No"]:
        d[col] = d[col].str.replace(r"\.0+$", "", regex=True)

    if "Shukran_Code" not in d.columns:
        d["Shukran_Code"] = pd.NA
    d["Shukran_Code"] = d["Shukran_Code"].astype("string")
    if "Pay_Type" not in d.columns:
        d["Pay_Type"] = "غير محدد"
    if "Paid_Flag" not in d.columns:
        d["Paid_Flag"] = False
    d["_cash"] = d["Pay_Type"].eq("نقد")
    d["_credit"] = d["Pay_Type"].eq("آجل")
    d["Paid_Flag"] = d["Paid_Flag"].astype(bool)
    if "Paid_Amt" not in d.columns:
        d["Paid_Amt"] = 0.0
    d["Paid_Amt"] = d["Paid_Amt"].fillna(0.0)

    d["Customer_Key"] = d["Customer_No"].fillna(d["Customer_Name"]).fillna("غير محدد")

    # صف بلا رقم فاتورة يُعامل كفاتورة مستقلة حتى لا تُدمج الصفوف معاً
    fallback = pd.Series([f"—#{i}" for i in d.index], index=d.index, dtype="string")
    d["Invoice_Key"] = d["Invoice_No"].where(d["Invoice_No"].notna(), fallback)

    invoices = (
        d.groupby(["Customer_Key", "Invoice_Key"], as_index=False, sort=False)
        .agg(
            Customer_No=("Customer_No", "first"),
            Customer_Name=("Customer_Name", "first"),
            Date=("Parsed_Date", "min"),
            Quantity=("Total_I", lambda s: s.sum(min_count=1)),
            Amount=("Amount", lambda s: s.sum(min_count=1)),
            Cash_Any=("_cash", "any"),
            Credit_Any=("_credit", "any"),
            Paid_Any=("Paid_Flag", "any"),
            Paid_Raw=("Paid_Amt", "sum"),
            Shukran_Code=("Shukran_Code", "first"),
        )
    )
    invoices["Invoice_Show"] = invoices["Invoice_Key"].where(
        ~invoices["Invoice_Key"].str.startswith("—#"), "—"
    )
    invoices["Customer_Name"] = invoices["Customer_Name"].fillna(invoices["Customer_Key"])

    # نوع الفاتورة: آجل إن وُجد سطر آجل، وإلا نقد. الفاتورة الآجلة تُعتبر مسدّدة إذا وُجدت علامة سداد (العمود B)
    invoices["Pay_Type"] = np.where(
        invoices["Credit_Any"], "آجل", np.where(invoices["Cash_Any"], "نقد", "غير محدد")
    )
    amt = invoices["Amount"].fillna(0.0)
    is_credit = invoices["Pay_Type"].eq("آجل")
    is_cash = invoices["Pay_Type"].eq("نقد")
    # السداد (العمود A): رصيد سداد كل عميل يُوزَّع على فواتيره الآجلة من الأقدم (FIFO)، المتبقي = المديونية
    paid_amt = _fifo_paid(invoices)
    if full is not None:
        inv_full, _ = build_customer_tables(full)
        fmap = inv_full.set_index(["Customer_Key", "Invoice_Key"])["Paid_Amount"]
        keys = list(zip(invoices["Customer_Key"], invoices["Invoice_Key"]))
        paid_amt = pd.Series(fmap.reindex(keys).fillna(0.0).values, index=invoices.index)
        paid_amt = np.minimum(paid_amt, amt)
    invoices["Cash_Amount"] = amt.where(is_cash, 0.0)
    invoices["Credit_Amount"] = amt.where(is_credit, 0.0)
    invoices["Paid_Amount"] = paid_amt.where(is_credit, 0.0)
    invoices["Debt"] = (amt - paid_amt).where(is_credit, 0.0)
    invoices["Paid"] = is_credit & (invoices["Debt"] <= 0.005) & (invoices["Paid_Amount"] > 0)
    invoices["Partial"] = is_credit & (invoices["Debt"] > 0.005) & (invoices["Paid_Amount"] > 0)

    customers = (
        invoices.groupby("Customer_Key", as_index=False, sort=False)
        .agg(
            Customer_No=("Customer_No", "first"),
            Customer_Name=("Customer_Name", "first"),
            Invoices=("Invoice_Key", "nunique"),
            Quantity=("Quantity", lambda s: s.sum(min_count=1)),
            Amount=("Amount", lambda s: s.sum(min_count=1)),
            Cash=("Cash_Amount", "sum"),
            Credit=("Credit_Amount", "sum"),
            Paid=("Paid_Amount", "sum"),
            Debt=("Debt", "sum"),
            Shukran_Code=("Shukran_Code", "first"),
        )
        .sort_values("Amount", ascending=False, na_position="last")
        .reset_index(drop=True)
    )
    grand = customers["Amount"].sum()
    customers["Share"] = customers["Amount"] / grand * 100 if grand else np.nan
    return invoices, customers


def invoice_type_label(pay_type, paid, partial=False):
    """نص نوع الفاتورة في الكشف: نقد / آجل · مسدّد / آجل · مستحق."""
    if pay_type == "نقد":
        return "نقد"
    if pay_type == "آجل":
        if paid:
            return "آجل · مسدّد"
        return "آجل · جزئي" if partial else "آجل · مستحق"
    return "—"


def invoice_details(inv):
    """تفاصيل أصناف كل فاتورة (كراتين لكل عبوة من أعمدة المنتجات في شيت Data) لعرض الفاتورة الرسمية."""
    out = {}
    cdf = globals().get("carton_df")
    if cdf is None or "Invoice_No" not in cdf.columns:
        cdf = None
    if cdf is not None:
        cn = cdf["Invoice_No"].astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
        cols = [(c, CARTON_COL_HEADERS.get(c, c)) for c in cdf.columns if "__" in str(c)]
    for r in inv.itertuples():
        if r.Pay_Type == "سداد":
            continue
        no = str(r.Invoice_Show)
        items = []
        if cdf is not None and no != "—":
            sub = cdf[cn == no]
            for c, h in cols:
                v = sub[c].sum(min_count=1) if len(sub) else np.nan
                if pd.notna(v) and abs(v) > 1e-9:
                    items.append([str(h).strip(), float(v)])
        out[no] = {
            "date": "" if pd.isna(r.Date) else pd.Timestamp(r.Date).strftime("%Y-%m-%d"),
            "type": invoice_type_label(r.Pay_Type, bool(r.Paid), bool(r.Partial)),
            "amount": float(r.Amount) if pd.notna(r.Amount) else 0.0,
            "qty": float(r.Quantity) if pd.notna(r.Quantity) else 0.0,
            "items": items,
        }
    return out


def customer_payments(view, key):
    """دفعات السداد (العمود A) لعميل: جدول Date / Amount من صفوف المبيعات."""
    d = view.copy()
    for col in ["Customer_No", "Customer_Name"]:
        d[col] = d[col].astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA, "<NA>": pd.NA})
    d["Customer_No"] = d["Customer_No"].str.replace(r"\.0+$", "", regex=True)
    d["_k"] = d["Customer_No"].fillna(d["Customer_Name"]).fillna("غير محدد")
    if "Paid_Amt" not in d.columns:
        return pd.DataFrame({"Date": [], "Amount": []})
    p = d[(d["_k"] == key) & (d["Paid_Amt"].fillna(0) > 0)]
    return pd.DataFrame({"Date": p["Parsed_Date"].values, "Amount": p["Paid_Amt"].values})


def build_statement_table(inv, pays=None):
    """كشف حساب عميل: الفواتير + دفعات السداد بالتاريخ + النوع + الرصيد التراكمي + صف الإجمالي."""
    inv = inv.sort_values(["Date", "Invoice_Show"]).reset_index(drop=True)
    if pays is not None and len(pays):
        pr = pd.DataFrame({
            "Date": pd.to_datetime(pays["Date"]), "Invoice_Show": "—", "Pay_Type": "سداد",
            "Paid": False, "Partial": False, "Quantity": np.nan,
            "Amount": -pays["Amount"].astype(float).values,
        })
        inv = pd.concat([inv, pr], ignore_index=True).sort_values(
            ["Date", "Pay_Type"], kind="stable").reset_index(drop=True)
    inv["Cumulative"] = inv["Amount"].fillna(0).clip(lower=0).cumsum()

    stmt = pd.DataFrame({
        "التاريخ": inv["Date"].dt.strftime("%Y-%m-%d"),
        "رقم الفاتورة": inv["Invoice_Show"].astype(str),
        "النوع": ["دفعة سداد" if p == "سداد" else invoice_type_label(p, bool(x), bool(y)) for p, x, y in zip(inv["Pay_Type"], inv["Paid"], inv["Partial"])],
        "الكمية (كرتون)": inv["Quantity"],
        "المبلغ (SAR)": inv["Amount"],
        "الإجمالي التراكمي (SAR)": inv["Cumulative"],
    })
    closing = pd.DataFrame([{
        "التاريخ": "الإجمالي",
        "رقم الفاتورة": f"{int((inv['Pay_Type'] != 'سداد').sum()):,} فاتورة",
        "النوع": "",
        "الكمية (كرتون)": inv["Quantity"].sum(min_count=1),
        "المبلغ (SAR)": inv["Amount"].clip(lower=0).sum(min_count=1),
        "الإجمالي التراكمي (SAR)": inv["Cumulative"].iloc[-1],
    }])
    return pd.concat([stmt, closing], ignore_index=True)



def qfmt(v):
    """كمية بالكرتون: عدد صحيح بلا أصفار عشرية، وبرقمين فقط إن كانت كسرية."""
    if pd.isna(v):
        return "—"
    v = float(v)
    return f"{v:,.0f}" if abs(v - round(v)) < 1e-9 else f"{v:,.2f}"


STATEMENT_CSS = """
* { box-sizing: border-box; }
html, body { margin:0; padding:0; background:transparent; overflow-x:hidden;
  font-family:"Segoe UI", Tahoma, "Noto Sans Arabic", Arial, sans-serif; color:#0F2540; }
#sheet { background:#FFFFFF; border:1px solid #D9E2EC; border-radius:14px; padding:16px 16px 12px; width:100%;
  container-type:inline-size; }
.lh { display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:10px;
  padding-bottom:12px; border-bottom:3px solid #0B2545; }
.lh .ar { text-align:right; font-weight:800; font-size:14px; line-height:1.55; color:#0B2545; }
.lh .en { text-align:left; direction:ltr; font-weight:700; font-size:12px; line-height:1.55; color:#334E68; }
.lh img { height:56px; width:auto; display:block; }
.title { display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin:12px 0 10px; }
.title b { font-size:15px; color:#0B2545; }
.title span { font-size:11.5px; color:#52637A; }
.cust { background:linear-gradient(100deg,#0B2545,#13315C); color:#FFFFFF; border-radius:10px;
  border-inline-start:5px solid #0E9F8E; padding:9px 12px; margin-bottom:10px; }
.cust .nm { font-weight:800; font-size:14px; line-height:1.5; }
.cust .mt { font-size:11.5px; color:#CFE0F1; margin-top:2px; }
.kpis { display:grid; grid-template-columns:repeat(4, 1fr); gap:8px; margin-bottom:10px; }
.kpi { border:1px solid #D9E2EC; border-top:3px solid #0E9F8E; border-radius:10px; padding:7px 9px; text-align:center; }
.kpi .l { font-size:11px; color:#52637A; font-weight:700; }
.kpi .v { font-size:16px; font-weight:800; color:#0B2545; direction:ltr; }
table { width:100%; border-collapse:collapse; font-size:12.5px; }
th { background:#0B2545; color:#FFFFFF; padding:7px 6px; font-weight:700; text-align:center; font-size:11.5px; }
td { padding:6px; border-bottom:1px solid #E2E8F0; text-align:center; white-space:nowrap; }
td.n { direction:ltr; font-variant-numeric:tabular-nums; }
tbody tr:nth-child(even) td { background:#F6F9FC; }
.bd { display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; }
.b-cash { background:#E3F6F3; color:#0B7F73; }
.b-paid { background:#E6F4EA; color:#1E7B3A; }
.b-part { background:#FEF3C7; color:#B45309; }
.b-due { background:#FDE8E8; color:#B42318; }
.kpi.kd-due { border-top-color:#D92D20; } .kpi.kd-due .v { color:#B42318; }
.kpi.kd-ok { border-top-color:#16A34A; } .kpi.kd-ok .v { color:#15803D; }
.acct { margin-top:10px; border:1px solid #D9E2EC; border-radius:10px; overflow:hidden; }
.acct .ah { background:#0B2545; color:#fff; font-weight:800; font-size:13px; padding:7px 12px; }
.acct .as { background:#F1F5F9; color:#52637A; font-size:11px; font-weight:700; padding:4px 12px; }
.acct .rw { display:flex; justify-content:space-between; gap:8px; padding:6px 12px; font-size:12.5px; border-bottom:1px solid #E2E8F0; }
.acct .rw b { direction:ltr; font-variant-numeric:tabular-nums; }
.acct .rw.due { background:#FDE8E8; color:#B42318; font-weight:800; }
.acct .rw.ok { background:#E6F4EA; color:#15803D; font-weight:800; }
tr.tot td { background:#E8EEF5 !important; font-weight:800; color:#0B2545; border-top:2px solid #0B2545; }
.foot { margin-top:8px; font-size:10.5px; color:#7A8AA0; display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; }
/* شاشة ضيقة (جوال): ترويسة مكدّسة وخط أصغر. الصورة المحمّلة بعرض 760 تبقى بالتخطيط العريض */
@container (max-width: 520px) {
  .lh { grid-template-columns:1fr; gap:6px; }
  .lh img { margin:0 auto; order:-1; height:48px; }
  .lh .ar, .lh .en { text-align:center; }
  .lh .ar { font-size:13px; }
  th { font-size:10px; padding:6px 3px; }
  td { font-size:11.5px; padding:6px 3px; }
  .kpis { grid-template-columns:repeat(2, 1fr); }
  .kpi .v { font-size:14px; }
  .acct .rw { font-size:11.5px; }
  th:last-child, td:last-child { display:none; }
  .kpi .l { font-size:10px; }
}
#dl { width:100%; height:44px; margin-top:10px; border:0; border-radius:11px; cursor:pointer;
  background:linear-gradient(100deg,#0E9F8E,#0B7F73); color:#FFFFFF; font-family:inherit;
  font-size:15px; font-weight:700; box-shadow:0 3px 10px rgba(14,159,142,.35); }
#dl:disabled { opacity:.7; cursor:wait; }
"""

STATEMENT_JS = """
(function () {
  var LABEL = __LABEL__, BUSY = __BUSY__, DONE = __DONE__, FAIL = __FAIL__, FILE = __FILE__;
  var SRCS = [
    "https://cdnjs.cloudflare.com/ajax/libs/html-to-image/1.11.11/html-to-image.min.js",
    "https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js",
    "https://unpkg.com/html-to-image@1.11.11/dist/html-to-image.js"
  ];
  var btn = document.getElementById("dl");
  var sheet = document.getElementById("sheet");
  var wrap = document.getElementById("wrap");
  btn.textContent = LABEL;

  function fit() {
    try {
      if (window.frameElement) {
        window.frameElement.style.height = (wrap.getBoundingClientRect().height + 6) + "px";
      }
    } catch (e) {}
  }
  fit();
  if (window.ResizeObserver) { new ResizeObserver(fit).observe(wrap); }
  window.addEventListener("load", fit);
  window.addEventListener("resize", fit);

  function loadLib(i) {
    return new Promise(function (resolve, reject) {
      if (window.htmlToImage) { resolve(); return; }
      if (i >= SRCS.length) { reject(new Error("library")); return; }
      var s = document.createElement("script");
      s.src = SRCS[i];
      s.onload = function () { window.htmlToImage ? resolve() : loadLib(i + 1).then(resolve, reject); };
      s.onerror = function () { loadLib(i + 1).then(resolve, reject); };
      document.head.appendChild(s);
    });
  }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  btn.addEventListener("click", async function () {
    btn.disabled = true;
    btn.textContent = BUSY;
    var oldW = sheet.style.width, oldMax = sheet.style.maxWidth;
    try {
      await loadLib(0);
      // عرض ثابت للصورة بغض النظر عن حجم الشاشة
      sheet.style.width = "760px";
      sheet.style.maxWidth = "760px";
      await sleep(250);
      var h = sheet.offsetHeight;
      var opts = { backgroundColor: "#FFFFFF", pixelRatio: 2, cacheBust: true, width: 760, height: h };
      var blob;
      try {
        blob = await window.htmlToImage.toBlob(sheet, opts);
      } catch (e1) {
        opts.skipFonts = true;
        blob = await window.htmlToImage.toBlob(sheet, opts);
      }
      if (!blob) { throw new Error("blob"); }
      var P = window.parent, pd = P.document;
      var url = P.URL.createObjectURL(blob);
      var a = pd.createElement("a");
      a.href = url; a.download = FILE;
      pd.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { P.URL.revokeObjectURL(url); }, 5000);
      btn.textContent = DONE;
    } catch (err) {
      btn.textContent = FAIL;
    } finally {
      sheet.style.width = oldW;
      sheet.style.maxWidth = oldMax;
      fit();
      setTimeout(function () { btn.textContent = LABEL; btn.disabled = false; }, 2800);
    }
  });
})();
"""


def statement_sheet_html(cust_name, cust_no, d_from, d_to, n_inv, qty, acct, stmt, file_name, inv_details=None):
    """كشف حساب العميل كورقة HTML (ترويسة الشركة + الجدول + ملخص الحساب) مع زر تحميلها كصورة PNG."""
    esc = html.escape

    def badge(label):
        cls = {"نقد": "b-cash", "آجل · مسدّد": "b-paid", "آجل · مستحق": "b-due", "آجل · جزئي": "b-part", "دفعة سداد": "b-paid"}.get(label)
        return f"<span class='bd {cls}'>{esc(label)}</span>" if cls else esc(label)

    inv_details = inv_details or {}

    def inv_link(no):
        if no in inv_details:
            return f"<a class='invl' href='#' data-k='{esc(no, quote=True)}'>{esc(no)}</a>"
        return esc(no)

    rows = []
    for _, r in stmt.iloc[:-1].iterrows():
        rows.append(
            "<tr>"
            f"<td>{esc(str(r['التاريخ']))}</td>"
            f"<td>{inv_link(str(r['رقم الفاتورة']))}</td>"
            f"<td>{badge(str(r['النوع']))}</td>"
            f"<td class='n'>{qfmt(r['الكمية (كرتون)'])}</td>"
            f"<td class='n'>{num(r['المبلغ (SAR)'])}</td>"
            f"<td class='n'>{num(r['الإجمالي التراكمي (SAR)'])}</td>"
            "</tr>"
        )
    c = stmt.iloc[-1]
    rows.append(
        "<tr class='tot'>"
        f"<td>{esc(str(c['التاريخ']))}</td>"
        f"<td>{esc(str(c['رقم الفاتورة']))}</td>"
        "<td></td>"
        f"<td class='n'>{qfmt(c['الكمية (كرتون)'])}</td>"
        f"<td class='n'>{num(c['المبلغ (SAR)'])}</td>"
        f"<td class='n'>{num(c['الإجمالي التراكمي (SAR)'])}</td>"
        "</tr>"
    )

    def line(label, value, cls=""):
        return f"<div class='rw {cls}'><span>{label}</span><b>{num(value)}</b></div>"

    debt_all = float(acct["debt_all"])
    debt_cls = "due" if debt_all > 0.005 else "ok"
    account_box = (
        "<div class='acct'>"
        "<div class='ah'>ملخص الحساب</div>"
        "<div class='as'>خلال الفترة المحددة</div>"
        + line("إجمالي السحبيات (نقد + آجل)", acct["amount"])
        + line("مشتريات نقد", acct["cash"])
        + line("مشتريات آجل", acct["credit"])
        + line("إجمالي الدفعات (السداد)", acct.get("pay", acct["paid"]))
        + line("المسدّد من الآجل", acct["paid"])
        + line("المديونية في الفترة (آجل غير مسدّد)", acct["debt_period"])
        + line("إجمالي المديونية على العميل", acct["debt_all"], debt_cls)
        + "</div>"
    )

    issued = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%d %H:%M")
    js = (
        STATEMENT_JS
        .replace("__LABEL__", json.dumps("📸 تحميل كشف الحساب (صورة PNG)"))
        .replace("__BUSY__", json.dumps("⏳ جارٍ إنشاء الصورة..."))
        .replace("__DONE__", json.dumps("✅ تم تحميل الصورة"))
        .replace("__FAIL__", json.dumps("⚠️ تعذّر إنشاء الصورة"))
        .replace("__FILE__", json.dumps(file_name))
    )

    return (
        "<!doctype html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<style>{STATEMENT_CSS}{INVOICE_CSS}</style></head><body>"
        "<div id='wrap'>"
        "<div id='sheet'>"
        "<div class='lh'>"
        f"<div class='ar'>{esc(COMPANY_AR)}</div>"
        f"<img alt='logo' src='data:image/png;base64,{LOGO_B64}'>"
        f"<div class='en'>{esc(COMPANY_EN)}</div>"
        "</div>"
        "<div class='title'><b>كشف حساب عميل</b>"
        f"<span>من {esc(str(d_from))} إلى {esc(str(d_to))}</span></div>"
        "<div class='cust'>"
        f"<div class='nm'>👤 {esc(str(cust_name))}</div>"
        f"<div class='mt'>رقم العميل: {esc(str(cust_no))}</div>"
        "</div>"
        "<div class='kpis'>"
        f"<div class='kpi'><div class='l'>عدد الفواتير</div><div class='v'>{n_inv:,}</div></div>"
        f"<div class='kpi'><div class='l'>الكمية (كرتون)</div><div class='v'>{qfmt(qty)}</div></div>"
        f"<div class='kpi'><div class='l'>سحبيات الفترة (SAR)</div><div class='v'>{num(acct['amount'])}</div></div>"
        f"<div class='kpi kd-{debt_cls}'><div class='l'>إجمالي المديونية (SAR)</div><div class='v'>{num(debt_all)}</div></div>"
        "</div>"
        "<table><thead><tr>"
        "<th>التاريخ</th><th>رقم الفاتورة</th><th>النوع</th><th>الكمية (كرتون)</th>"
        "<th>المبلغ (SAR)</th><th>الإجمالي التراكمي (SAR)</th>"
        "</tr></thead><tbody>"
        + "".join(rows) +
        "</tbody></table>"
        + account_box +
        f"<div class='foot'><span>تاريخ الإصدار: {issued}</span>"
        "<span>الكميات بالكرتون · المبالغ بالريال السعودي (SAR)</span></div>"
        "</div>"
        "<button id='dl'></button>"
        "</div>"
        "<div id='ivm' hidden></div>"
        f"<script>{js}</script>"
        + _invoice_script(inv_details, cust_name, cust_no, issued) +
        "</body></html>"
    )


INVOICE_CSS = """
a.invl { color:#0B5ED7; font-weight:800; text-decoration:underline; cursor:pointer; }
html, body { position:relative; }
#ivm { position:absolute; top:0; left:0; right:0; bottom:0; background:rgba(11,37,69,.55); z-index:50; padding:0 10px; }
#ivm[hidden] { display:none; }
.ivp { background:#fff; max-width:720px; margin:0 auto; border-radius:12px; padding:16px; border:1px solid #D9E2EC; }
.ivp .lh { display:flex; align-items:center; justify-content:space-between; gap:8px; border-bottom:3px solid #0B2545; padding-bottom:8px; }
.ivp .lh img { height:46px; }
.ivp .lh .a { font-weight:800; font-size:12.5px; color:#0B2545; }
.ivp .lh .e { font-weight:700; font-size:11px; color:#334E68; direction:ltr; }
.ivp h3 { margin:10px 0 6px; text-align:center; color:#0B2545; font-size:17px; }
.ivp .meta { display:grid; grid-template-columns:1fr 1fr; gap:4px 12px; font-size:12.5px; margin-bottom:8px; }
.ivp .meta span { color:#52637A; } .ivp .meta b { color:#0F2540; }
.ivp table { width:100%; border-collapse:collapse; font-size:12.5px; }
.ivp th { background:#0B2545; color:#fff; padding:6px; } .ivp td { padding:6px; border-bottom:1px solid #E2E8F0; text-align:center; }
.ivp td.t { text-align:right; } .ivp tr.tt td { background:#E8EEF6; font-weight:800; }
.ivp .sum { margin-top:8px; border:1px solid #D9E2EC; border-radius:8px; overflow:hidden; font-size:13px; }
.ivp .sum div { display:flex; justify-content:space-between; padding:6px 10px; border-bottom:1px solid #E2E8F0; }
.ivp .sum div.g { background:#0B2545; color:#fff; font-weight:800; }
.ivp .sig { display:flex; justify-content:space-between; margin-top:22px; font-size:12px; color:#52637A; }
.ivp .sig span { border-top:1px solid #94A3B8; padding-top:4px; width:42%; text-align:center; }
.ivp .x { display:block; margin:12px auto 0; padding:9px 26px; border:0; border-radius:10px; background:#0B2545; color:#fff; font-weight:800; cursor:pointer; }
"""


INVOICE_JS = r"""
(function(){
  var D = __DATA__, H = __HEAD__;
  var M = document.getElementById('ivm');
  function e(t){ var d=document.createElement('div'); d.textContent = (t==null?'':t); return d.innerHTML; }
  function f(v){ return Number(v||0).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}); }
  function q(v){ return Number(v||0).toLocaleString('en-US',{maximumFractionDigits:0}); }
  function refit(){ try{ if(window.fit) window.fit(); }catch(x){} }
  function show(k){
    var v = D[k]; if(!v) return;
    var rows = '', i = 0;
    (v.items||[]).forEach(function(it){ i++; rows += '<tr><td>'+i+'</td><td class="t">'+e(it[0])+'</td><td>'+q(it[1])+'</td></tr>'; });
    if(!rows) rows = '<tr><td colspan="3">لا تتوفر تفاصيل الأصناف لهذه الفاتورة</td></tr>';
    M.innerHTML =
      '<div class="ivp"><div class="lh"><div class="a">'+e(H.ar)+'</div><img src="'+H.logo+'"><div class="e">'+e(H.en)+'</div></div>'
      + '<h3>فاتورة مبيعات</h3>'
      + '<div class="meta"><div><span>رقم الفاتورة: </span><b>'+e(k)+'</b></div><div><span>التاريخ: </span><b>'+e(v.date)+'</b></div>'
      + '<div><span>العميل: </span><b>'+e(H.cust)+'</b></div><div><span>رقم العميل: </span><b>'+e(H.no)+'</b></div>'
      + '<div><span>نوع الدفع: </span><b>'+e(v.type)+'</b></div></div>'
      + '<table><thead><tr><th>#</th><th>الصنف</th><th>الكمية (كرتون)</th></tr></thead><tbody>'+rows
      + '<tr class="tt"><td></td><td class="t">إجمالي الكمية</td><td>'+q(v.qty)+'</td></tr></tbody></table>'
      + '<div class="sum"><div class="g"><span>إجمالي الفاتورة (SAR)</span><b>'+f(v.amount)+'</b></div></div>'
      + '<div class="sig"><span>توقيع المندوب</span><span>توقيع العميل</span></div>'
      + '<div style="text-align:center;font-size:11px;color:#52637A;margin-top:8px">تاريخ الإصدار: '+e(H.issued)+'</div>'
      + '<button class="x" id="ivx">إغلاق</button></div>';
    M.hidden = false;
    var off = 10;
    try { var r = window.frameElement.getBoundingClientRect(); off = Math.max(10, -r.top + 10); } catch (x) {}
    var p = M.firstChild; p.style.marginTop = off + 'px';
    var mx = document.documentElement.scrollHeight - p.offsetHeight - 10;
    if (off > mx) p.style.marginTop = Math.max(10, mx) + 'px';
    document.getElementById('ivx').onclick = function(){ M.hidden = true; };
  }
  document.addEventListener('click', function(ev){
    var a = ev.target.closest && ev.target.closest('a.invl');
    if(a){ ev.preventDefault(); show(a.getAttribute('data-k')); }
    else if(ev.target === M){ M.hidden = true; }
  });
})();
"""


def _invoice_script(details, cust_name, cust_no, issued):
    data = json.dumps(details, ensure_ascii=False).replace("</", "<\\/")
    head = json.dumps({
        "ar": COMPANY_AR, "en": COMPANY_EN, "logo": "data:image/png;base64," + LOGO_B64,
        "cust": str(cust_name), "no": str(cust_no), "issued": issued,
    }, ensure_ascii=False).replace("</", "<\\/")
    return "<script>" + INVOICE_JS.replace("__DATA__", data).replace("__HEAD__", head) + "</script>"


# ---------- QR Code (بايت، تصحيح M، الإصدارات 1-4) بلا مكتبات خارجية ----------
_QR_VER = {1: (16, 10, 1), 2: (28, 16, 1), 3: (44, 26, 1), 4: (64, 18, 2)}  # data cw, ec cw per block, blocks
_QR_ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26]}


def _gf_tables():
    exp, log, x = [0] * 512, [0] * 256, 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x <<= 1
        if x & 0x100:
            x ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    return exp, log


_GF_EXP, _GF_LOG = _gf_tables()


def _rs_remainder(data, n_ec):
    gen = [1]
    for i in range(n_ec):
        nxt = [0] * (len(gen) + 1)
        for j, g in enumerate(gen):
            nxt[j] ^= g
            if g:
                nxt[j + 1] ^= _GF_EXP[_GF_LOG[g] + i]
        gen = nxt
    rem = [0] * n_ec
    for b in data:
        f = b ^ rem[0]
        rem = rem[1:] + [0]
        if f:
            for k in range(n_ec):
                if gen[k + 1]:
                    rem[k] ^= _GF_EXP[_GF_LOG[gen[k + 1]] + _GF_LOG[f]]
    return rem


def qr_matrix(text):
    """مصفوفة QR (قائمة صفوف من 0/1) للنص؛ ترفع ValueError إن زاد عن السعة."""
    raw = str(text).encode("utf-8")
    ver = next((v for v, (dc, _, _) in _QR_VER.items() if len(raw) <= dc - 2), None)
    if ver is None or not raw:
        raise ValueError("qr")
    dcw, ecn, nblk = _QR_VER[ver]
    bits = "0100" + format(len(raw), "08b") + "".join(format(b, "08b") for b in raw)
    bits += "0" * min(4, dcw * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    pad = [0xEC, 0x11]
    while len(data) < dcw:
        data.append(pad[(len(data) - len(bits) // 8) % 2])
    per = dcw // nblk
    blocks = [data[i * per:(i + 1) * per] for i in range(nblk)]
    ecs = [_rs_remainder(b, ecn) for b in blocks]
    final = [b[i] for i in range(per) for b in blocks] + [e[i] for i in range(ecn) for e in ecs]
    stream = "".join(format(b, "08b") for b in final) + "0" * (7 if ver >= 2 else 0)

    n = 17 + 4 * ver
    base = [[0] * n for _ in range(n)]
    fn = [[False] * n for _ in range(n)]

    def setf(r, c, v):
        base[r][c] = 1 if v else 0
        fn[r][c] = True

    for (r0, c0) in [(0, 0), (0, n - 7), (n - 7, 0)]:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < n and 0 <= c < n:
                    ring = max(abs(dr - 3), abs(dc - 3))
                    setf(r, c, ring != 2 and ring != 4 and 0 <= dr <= 6 and 0 <= dc <= 6)
    for i in range(8, n - 8):
        setf(6, i, i % 2 == 0)
        setf(i, 6, i % 2 == 0)
    pos = _QR_ALIGN[ver]
    for r0 in pos:
        for c0 in pos:
            if fn[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    setf(r0 + dr, c0 + dc, max(abs(dr), abs(dc)) != 1)
    setf(n - 8, 8, True)  # dark module
    for i in range(9):  # حجز مناطق الصيغة
        if not fn[8][i]:
            setf(8, i, False)
        if not fn[i][8]:
            setf(i, 8, False)
    for i in range(8):
        if not fn[8][n - 1 - i]:
            setf(8, n - 1 - i, False)
        if not fn[n - 1 - i][8]:
            setf(n - 1 - i, 8, False)
    setf(n - 8, 8, True)

    cells, k, up, c = [], 0, True, n - 1
    while c > 0:
        if c == 6:
            c -= 1
        rows = range(n - 1, -1, -1) if up else range(n)
        for r in rows:
            for cc in (c, c - 1):
                if not fn[r][cc]:
                    cells.append((r, cc))
        up = not up
        c -= 2

    masks = [
        lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0, lambda r, c: (r // 2 + c // 3) % 2 == 0,
        lambda r, c: (r * c) % 2 + (r * c) % 3 == 0, lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
        lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
    ]

    def fmt_bits(mask):
        d = mask  # ECC M = 00
        rem = d
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        return ((d << 10) | rem) ^ 0x5412

    def build(mask):
        m = [row[:] for row in base]
        for i, (r, cc) in enumerate(cells):
            v = int(stream[i]) if i < len(stream) else 0
            m[r][cc] = v ^ (1 if masks[mask](r, cc) else 0)
        f = fmt_bits(mask)
        g = lambda i: (f >> i) & 1
        for i in range(6):
            m[i][8] = g(i)
        m[7][8], m[8][8], m[8][7] = g(6), g(7), g(8)
        for i in range(9, 15):
            m[8][14 - i] = g(i)
        for i in range(8):
            m[8][n - 1 - i] = g(i)
        for i in range(8, 15):
            m[n - 15 + i][8] = g(i)
        m[n - 8][8] = 1
        return m

    def penalty(m):
        p = 0
        for grid in (m, [list(x) for x in zip(*m)]):
            for row in grid:
                run = 1
                for i in range(1, n):
                    if row[i] == row[i - 1]:
                        run += 1
                    else:
                        p += run - 2 if run >= 5 else 0
                        run = 1
                p += run - 2 if run >= 5 else 0
                s = "".join(map(str, row))
                p += 40 * (s.count("10111010000") + s.count("00001011101"))
        for r in range(n - 1):
            for cc in range(n - 1):
                if m[r][cc] == m[r][cc + 1] == m[r + 1][cc] == m[r + 1][cc + 1]:
                    p += 3
        dark = sum(map(sum, m)) * 100 // (n * n)
        return p + 10 * (abs(dark - 50) // 5)

    best = min((build(k) for k in range(8)), key=penalty)
    return ["".join(map(str, row)) for row in best]


def qr_svg(rows, quiet=4):
    """QR كـ SVG واحد (مسار) مع هامش هادئ."""
    n = len(rows)
    tot = n + 2 * quiet
    d = "".join(
        f"M{c + quiet} {r + quiet}h1v1h-1z" for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "1"
    )
    return (
        f"<svg viewBox='0 0 {tot} {tot}' xmlns='http://www.w3.org/2000/svg' class='bars' shape-rendering='crispEdges'>"
        f"<rect width='{tot}' height='{tot}' fill='#fff'/><path d='{d}' fill='#000'/></svg>"
    )



CODE128_PATTERNS = "212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 221312 231212 112232 122132 122231 113222 123122 123221 223211 221132 221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 212123 212321 232121 111323 131123 131321 112313 132113 132311 211313 231113 231311 112133 112331 132131 113123 113321 133121 313121 211331 231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 314111 221411 431111 111224 111422 121124 121421 141122 141221 112214 112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 214121 412121 111143 111341 131141 114113 114311 411113 411311 113141 114131 311141 411131 211412 211214 211232 2331112".split()


def code128_widths(text):
    """ترميز Code 128 (يختار C للأرقام الزوجية وإلا B) ويعيد أعراض الأشرطة/الفراغات كسلسلة أرقام."""
    text = str(text)
    if not text or any(ord(ch) < 32 or ord(ch) > 126 for ch in text):
        raise ValueError("code")
    if text.isdigit() and len(text) % 2 == 0 and len(text) >= 2:
        values = [105] + [int(text[i:i + 2]) for i in range(0, len(text), 2)]
    else:
        values = [104] + [ord(ch) - 32 for ch in text]
    check = (values[0] + sum(v * i for i, v in enumerate(values[1:], start=1))) % 103
    values += [check, 106]
    return "".join(CODE128_PATTERNS[v] for v in values)


def barcode_svg(widths, bar_h=150):
    """باركود كـ SVG (مع هامش هادئ 10 وحدات) بلا أي مكتبة خارجية."""
    quiet = 10
    x, rects = quiet, []
    for i, ch in enumerate(widths):
        w = int(ch)
        if i % 2 == 0:
            rects.append(f"<rect x='{x}' y='0' width='{w}' height='{bar_h}'/>")
        x += w
    total = x + quiet
    return (
        f"<svg viewBox='0 0 {total} {bar_h}' preserveAspectRatio='none' xmlns='http://www.w3.org/2000/svg' "
        f"class='bars' shape-rendering='crispEdges'><rect width='{total}' height='{bar_h}' fill='#fff'/>"
        f"<g fill='#000'>{''.join(rects)}</g></svg>"
    )


SHUKRAN_CSS = """
* { box-sizing:border-box; }
html, body { margin:0; padding:0; background:transparent; font-family:"Segoe UI", Tahoma, "Noto Sans Arabic", Arial, sans-serif; color:#0F2540; }
#card { background:#fff; border:1px solid #D9E2EC; border-radius:14px; padding:16px; text-align:center; }
.brand { display:flex; align-items:center; justify-content:center; gap:10px; padding-bottom:10px; border-bottom:3px solid #0B2545; }
.brand img { height:44px; width:auto; }
.brand b { font-size:15px; color:#0B2545; }
.cap { margin:12px 0 4px; font-weight:800; font-size:17px; color:#0B2545; }
.sub { color:#52637A; font-size:12px; margin-bottom:10px; }
.cust { background:linear-gradient(100deg,#0B2545,#13315C); color:#fff; border-radius:10px;
  border-inline-start:5px solid #0E9F8E; padding:9px 12px; text-align:right; margin-bottom:14px; }
.cust .nm { font-weight:800; font-size:14px; line-height:1.5; }
.cust .mt { font-size:11.5px; color:#CFE0F1; margin-top:2px; }
.bcbox { background:#fff; border:1px dashed #B8C4D3; border-radius:10px; padding:14px 10px 8px; }
.bars { width:100%; max-width:300px; height:auto; aspect-ratio:1; display:block; margin:0 auto; }
.code { direction:ltr; font-family:"Courier New", monospace; font-size:20px; font-weight:700; letter-spacing:3px; margin-top:6px; color:#000; word-break:break-all; }
#dl { width:100%; height:44px; margin-top:12px; border:0; border-radius:11px; cursor:pointer;
  background:linear-gradient(100deg,#0E9F8E,#0B7F73); color:#fff; font-family:inherit; font-size:15px; font-weight:700; }
#dl:disabled { opacity:.7; }
"""

SHUKRAN_JS = """
(function () {
  var ROWS = __ROWS__, CODE = __CODE__, NAME = __NAME__, NO = __NO__, FILE = __FILE__, LOGO = __LOGO__;
  var LABEL = "📸 تحميل رمز QR (صورة PNG)";
  var btn = document.getElementById("dl"), card = document.getElementById("card");
  btn.textContent = LABEL;
  function fit() { try { if (window.frameElement) window.frameElement.style.height = (card.getBoundingClientRect().height + 70) + "px"; } catch (e) {} }
  fit(); window.addEventListener("load", fit); window.addEventListener("resize", fit);

  function draw(img) {
    var M = 10, Q = 4, N = ROWS.length, i, j;
    var bw = (N + 2 * Q) * M, cw = Math.max(bw + 80, 760), ch = (img ? 108 : 24) + 114 + bw + 40 + 50;
    var c = document.createElement("canvas"); c.width = cw; c.height = ch;
    var g = c.getContext("2d");
    g.fillStyle = "#fff"; g.fillRect(0, 0, cw, ch);
    var y = 24;
    if (img) { var lh = 70, lw = img.width * lh / img.height; g.drawImage(img, (cw - lw) / 2, y, lw, lh); y += lh + 14; }
    g.textAlign = "center"; g.fillStyle = "#0B2545";
    g.font = "bold 26px Tahoma, Arial, sans-serif"; g.fillText("Shukran App", cw / 2, y + 22); y += 40;
    g.font = "bold 24px Tahoma, Arial, sans-serif"; g.direction = "rtl"; g.fillText(NAME, cw / 2, y + 22); y += 34;
    g.direction = "ltr"; g.fillStyle = "#52637A"; g.font = "18px Tahoma, Arial, sans-serif";
    g.fillText("Customer No: " + NO, cw / 2, y + 18); y += 40;
    var x0 = (cw - bw) / 2;
    g.fillStyle = "#fff"; g.fillRect(x0, y, bw, bw);
    g.fillStyle = "#000";
    for (i = 0; i < N; i++) for (j = 0; j < N; j++) if (ROWS[i].charAt(j) === "1") g.fillRect(x0 + (j + Q) * M, y + (i + Q) * M, M, M);
    y += bw + 40;
    g.fillStyle = "#000"; g.font = "bold 30px 'Courier New', monospace";
    g.fillText(CODE.split("").join(" "), cw / 2, y);
    return c;
  }
  function save(c) {
    c.toBlob(function (blob) {
      var P = window.parent, pd = P.document, url = P.URL.createObjectURL(blob);
      var a = pd.createElement("a"); a.href = url; a.download = FILE;
      pd.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { P.URL.revokeObjectURL(url); }, 5000);
      btn.textContent = "✅ تم تحميل الصورة";
      setTimeout(function () { btn.textContent = LABEL; btn.disabled = false; }, 2500);
    }, "image/png");
  }
  btn.addEventListener("click", function () {
    btn.disabled = true;
    var img = new Image();
    img.onload = function () { save(draw(img)); };
    img.onerror = function () { save(draw(null)); };
    img.src = LOGO;
  });
})();
"""


def shukran_card_html(cust_name, cust_no, code, file_name):
    """بطاقة باركود العميل (QR) مع تحميل PNG عالي الدقة مرسوم مباشرة على canvas."""
    esc = html.escape
    rows = qr_matrix(code)
    js = (
        SHUKRAN_JS
        .replace("__ROWS__", json.dumps(rows))
        .replace("__CODE__", json.dumps(str(code)))
        .replace("__NAME__", json.dumps(str(cust_name)))
        .replace("__NO__", json.dumps(str(cust_no)))
        .replace("__FILE__", json.dumps(file_name))
        .replace("__LOGO__", json.dumps("data:image/png;base64," + LOGO_B64))
    )
    return (
        "<!doctype html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<style>{SHUKRAN_CSS}</style></head><body>"
        "<div id='wrap'><div id='card'>"
        f"<div class='brand'><img alt='logo' src='data:image/png;base64,{LOGO_B64}'><b>{esc(COMPANY_AR)}</b></div>"
        "<div class='cap'>Shukran App</div><div class='sub'>رمز QR للعميل · امسحه من تطبيق شكران</div>"
        f"<div class='cust'><div class='nm'>👤 {esc(str(cust_name))}</div><div class='mt'>رقم العميل: {esc(str(cust_no))}</div></div>"
        f"<div class='bcbox'>{qr_svg(rows)}<div class='code'>{esc(str(code))}</div></div>"
        "<button id='dl'></button></div></div>"
        f"<script>{js}</script></body></html>"
    )


def render_customer_statement(all_df, default_view, year_value):
    """بطاقة كشف حساب وفواتير وإجمالي كميات ومديونية العملاء، بفترة مرنة قابلة للتغيير."""
    xlsx_mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    a_min, a_max = all_df["Date_Only"].min(), all_df["Date_Only"].max()
    dv_min, dv_max = default_view["Date_Only"].min(), default_view["Date_Only"].max()

    with st.container(key="card_statement"):
        st.markdown('<div class="panel-heading">🧾 كشف حساب وفواتير العملاء</div>', unsafe_allow_html=True)

        # ---------- فترة الكشف (مرنة) ----------
        presets = ["فترة الجدول اليومي", "آخر 7 أيام", "آخر 30 يوماً", "السنة كاملة", "نطاق مخصص"]
        preset = st.selectbox("📆 فترة الكشف", presets, key="stmt_period")

        if preset == "آخر 7 أيام":
            start_d, end_d = max(a_min, a_max - timedelta(days=6)), a_max
        elif preset == "آخر 30 يوماً":
            start_d, end_d = max(a_min, a_max - timedelta(days=29)), a_max
        elif preset == "السنة كاملة":
            yr = all_df[all_df["Year"] == int(year_value)]
            start_d, end_d = (yr["Date_Only"].min(), yr["Date_Only"].max()) if not yr.empty else (a_min, a_max)
        elif preset == "نطاق مخصص":
            picked = st.date_input(
                "اختر نطاق التواريخ:",
                value=(dv_min, dv_max),
                min_value=a_min,
                max_value=a_max,
                key="stmt_range",
            )
            if isinstance(picked, (tuple, list)) and len(picked) == 2:
                start_d, end_d = picked
            else:
                start_d, end_d = dv_min, dv_max
                st.caption("ℹ️ اختر تاريخ النهاية لإكمال النطاق.")
        else:
            start_d, end_d = dv_min, dv_max

        if preset == "فترة الجدول اليومي":
            view = default_view
        else:
            view = all_df[(all_df["Date_Only"] >= start_d) & (all_df["Date_Only"] <= end_d)]

        if view.empty:
            st.info("لا توجد مبيعات في الفترة المحددة.")
            return

        invoices, customers = build_customer_tables(view, all_df)

        # المديونية والسحبيات الإجمالية لكل عميل عبر كل الفترات (الرصيد الفعلي لا يتأثر بفلتر التاريخ)
        invoices_all, customers_all = build_customer_tables(all_df)
        all_map = customers_all.set_index("Customer_Key")
        customers["Debt_All"] = customers["Customer_Key"].map(all_map["Debt"]).fillna(0.0)
        customers["Amount_All"] = customers["Customer_Key"].map(all_map["Amount"]).fillna(0.0)

        d_min, d_max = view["Date_Only"].min(), view["Date_Only"].max()
        st.caption(
            f"📆 {d_min} ← {d_max}  ·  👥 {len(customers):,} عميل  ·  🧾 {len(invoices):,} فاتورة"
            f"  ·  💳 مديونية العملاء: {num(customers['Debt_All'].sum())}"
        )

        tab_sum, tab_cust, tab_credit, tab_shukran = st.tabs(
            ["👥 ملخص العملاء", "🧾 كشف حساب عميل", "💳 أرصدة العملاء الآجل", "🎫 Shukran App barcode"]
        )

        # ---------- ملخص العملاء ----------
        with tab_sum:
            summary_df = pd.DataFrame({
                "رقم العميل": customers["Customer_No"].fillna("—").astype(str),
                "اسم العميل": customers["Customer_Name"].astype(str),
                "الفواتير": customers["Invoices"],
                "الكمية (كرتون)": customers["Quantity"],
                "السحبيات (SAR)": customers["Amount"],
                "المديونية (SAR)": customers["Debt_All"],
                "% من الإجمالي": customers["Share"],
            })
            styler = summary_df.style.format(
                {
                    "الفواتير": "{:,.0f}",
                    "الكمية (كرتون)": qfmt,
                    "السحبيات (SAR)": "{:,.2f}",
                    "المديونية (SAR)": "{:,.2f}",
                    "% من الإجمالي": "{:.1f}%",
                },
                na_rep="—",
            )
            apply_fn = styler.map if hasattr(styler, "map") else styler.applymap
            styler = apply_fn(
                lambda v: f"color:{C['red']}; font-weight:700" if pd.notna(v) and v > 0.005 else "",
                subset=["المديونية (SAR)"],
            )
            st.dataframe(
                styler,
                use_container_width=True,
                hide_index=True,
                height=min(420, 35 * (len(summary_df) + 1) + 3),
            )

            summary_export = pd.DataFrame({
                "رقم العميل": customers["Customer_No"].fillna("—").astype(str),
                "اسم العميل": customers["Customer_Name"].astype(str),
                "الفواتير": customers["Invoices"],
                "الكمية (كرتون)": customers["Quantity"],
                "السحبيات (SAR)": customers["Amount"],
                "نقد (SAR)": customers["Cash"],
                "آجل (SAR)": customers["Credit"],
                "المسدّد من الآجل (SAR)": customers["Paid"],
                "مديونية الفترة (SAR)": customers["Debt"],
                "المديونية الكلية (SAR)": customers["Debt_All"],
            })
            invoices_export = pd.DataFrame({
                "رقم العميل": invoices["Customer_No"].fillna("—").astype(str),
                "اسم العميل": invoices["Customer_Name"].astype(str),
                "التاريخ": invoices["Date"].dt.strftime("%Y-%m-%d"),
                "رقم الفاتورة": invoices["Invoice_Show"].astype(str),
                "النوع": [invoice_type_label(p, bool(x), bool(y)) for p, x, y in zip(invoices["Pay_Type"], invoices["Paid"], invoices["Partial"])],
                "الكمية (كرتون)": invoices["Quantity"],
                "المبلغ (SAR)": invoices["Amount"],
            }).sort_values(["اسم العميل", "التاريخ"])

            st.download_button(
                "📥 تحميل ملخص العملاء والفواتير (Excel)",
                data=excel_bytes({"Customers": summary_export, "Invoices": invoices_export}),
                file_name=f"Customers_Summary_{d_min}_{d_max}.xlsx",
                mime=xlsx_mime,
                use_container_width=True,
                key="dl_customers_summary",
            )

        # ---------- كشف حساب عميل ----------
        with tab_cust:
            labels = {}
            for row in customers.itertuples():
                no = row.Customer_No
                name = str(row.Customer_Name)
                labels[row.Customer_Key] = (
                    f"{name} — {no}" if pd.notna(no) and str(no) != name else name
                )

            chosen = st.selectbox(
                "🔎 اختر العميل (اكتب للبحث):",
                list(labels.keys()),
                format_func=lambda k: labels[k],
            )

            cust = customers[customers["Customer_Key"] == chosen].iloc[0]
            inv = invoices[invoices["Customer_Key"] == chosen].copy()
            pays = customer_payments(view, chosen)
            stmt = build_statement_table(inv, pays)
            inv_details = invoice_details(inv)

            acct = {
                "amount": cust["Amount"],
                "cash": cust["Cash"],
                "credit": cust["Credit"],
                "paid": cust["Paid"],
                "pay": float(pays["Amount"].sum()) if len(pays) else 0.0,
                "debt_period": cust["Debt"],
                "amount_all": cust["Amount_All"],
                "debt_all": cust["Debt_All"],
            }

            cust_no = "—" if pd.isna(cust["Customer_No"]) else str(cust["Customer_No"])
            safe_name = re.sub(r"[^\w\-]+", "_", str(cust["Customer_Name"])).strip("_")[:40] or "customer"

            components.html(
                statement_sheet_html(
                    cust["Customer_Name"], cust_no, d_min, d_max,
                    int(cust["Invoices"]), cust["Quantity"], acct,
                    stmt, f"Statement_{safe_name}_{d_min}_{d_max}.png", inv_details,
                ),
                height=820 + 32 * len(stmt),
                scrolling=False,
            )

        # ---------- أرصدة العملاء الآجل + تنبيهات تجاوز المهلة ----------
        with tab_credit:
            today = datetime.now(timezone(timedelta(hours=3))).date()
            debt_inv = invoices_all[invoices_all["Debt"] > 0.005].copy()
            if debt_inv.empty:
                st.success("✅ لا توجد أرصدة آجلة مستحقة على أي عميل.")
            else:
                debt_inv["Age"] = (pd.Timestamp(today) - debt_inv["Date"].dt.normalize()).dt.days
                debt_inv["Due"] = debt_inv["Date"].dt.normalize() + pd.Timedelta(days=CREDIT_MAX_DAYS)
                debt_inv["Over"] = debt_inv["Age"] > CREDIT_MAX_DAYS
                debt_inv["Over_Debt"] = debt_inv["Debt"].where(debt_inv["Over"], 0.0)

                bal = (
                    debt_inv.groupby("Customer_Key", as_index=False, sort=False)
                    .agg(
                        Customer_No=("Customer_No", "first"),
                        Customer_Name=("Customer_Name", "first"),
                        Open_Invoices=("Invoice_Key", "nunique"),
                        Debt=("Debt", "sum"),
                        Over_Debt=("Over_Debt", "sum"),
                        Over_Count=("Over", "sum"),
                        Oldest=("Date", "min"),
                        Max_Age=("Age", "max"),
                    )
                    .sort_values(["Over_Debt", "Max_Age"], ascending=False)
                    .reset_index(drop=True)
                )

                def status_of(age):
                    if age > CREDIT_MAX_DAYS:
                        return "🔴 متجاوز المهلة"
                    if age >= CREDIT_MAX_DAYS - 7:
                        return "🟠 قارب الانتهاء"
                    return "🟢 ضمن المهلة"

                bal["Status"] = bal["Max_Age"].map(status_of)

                n_over = int((bal["Over_Count"] > 0).sum())
                n_soon = int((bal["Status"] == "🟠 قارب الانتهاء").sum())
                if n_over:
                    st.error(
                        f"🚨 تنبيه: {n_over:,} عميل تجاوزت فواتيره الآجلة {CREDIT_MAX_DAYS} يوماً "
                        f"({int(bal['Over_Count'].sum()):,} فاتورة) بمبلغ متأخر {num(bal['Over_Debt'].sum())} SAR."
                    )
                if n_soon:
                    st.warning(f"⏳ {n_soon:,} عميل قارب على انتهاء مهلة {CREDIT_MAX_DAYS} يوماً (خلال 7 أيام).")
                if not n_over and not n_soon:
                    st.success(f"✅ جميع الفواتير الآجلة ضمن مهلة {CREDIT_MAX_DAYS} يوماً.")

                c1, c2, c3 = st.columns(3)
                c1.metric("إجمالي أرصدة الآجل (SAR)", num(bal["Debt"].sum()))
                c2.metric("المتأخر عن المهلة (SAR)", num(bal["Over_Debt"].sum()))
                c3.metric("عملاء عليهم رصيد", f"{len(bal):,}")

                bal_df = pd.DataFrame({
                    "الحالة": bal["Status"],
                    "رقم العميل": bal["Customer_No"].fillna("—").astype(str),
                    "اسم العميل": bal["Customer_Name"].astype(str),
                    "فواتير مفتوحة": bal["Open_Invoices"],
                    "الرصيد (SAR)": bal["Debt"],
                    "المتأخر (SAR)": bal["Over_Debt"],
                    "أقدم فاتورة": bal["Oldest"].dt.strftime("%Y-%m-%d"),
                    "أقصى عمر (يوم)": bal["Max_Age"],
                })
                st.dataframe(
                    bal_df.style.format(
                        {"فواتير مفتوحة": "{:,.0f}", "الرصيد (SAR)": "{:,.2f}",
                         "المتأخر (SAR)": "{:,.2f}", "أقصى عمر (يوم)": "{:,.0f}"}
                    ),
                    use_container_width=True,
                    hide_index=True,
                    height=min(420, 35 * (len(bal_df) + 1) + 3),
                )

                det = debt_inv.sort_values(["Over", "Age"], ascending=False)
                det_df = pd.DataFrame({
                    "الحالة": np.where(det["Over"], "🔴 متجاوزة", "🟢 ضمن المهلة"),
                    "رقم العميل": det["Customer_No"].fillna("—").astype(str).values,
                    "اسم العميل": det["Customer_Name"].astype(str).values,
                    "رقم الفاتورة": det["Invoice_Show"].astype(str).values,
                    "تاريخ الفاتورة": det["Date"].dt.strftime("%Y-%m-%d").values,
                    "آخر موعد للسداد": det["Due"].dt.strftime("%Y-%m-%d").values,
                    "العمر (يوم)": det["Age"].values,
                    "المبلغ (SAR)": det["Amount"].values,
                    "المسدّد (SAR)": det["Paid_Amount"].values,
                    "المتبقي (SAR)": det["Debt"].values,
                })
                with st.expander("📄 تفاصيل الفواتير الآجلة المفتوحة"):
                    st.dataframe(
                        det_df.style.format(
                            {"العمر (يوم)": "{:,.0f}", "المبلغ (SAR)": "{:,.2f}",
                             "المسدّد (SAR)": "{:,.2f}", "المتبقي (SAR)": "{:,.2f}"}
                        ),
                        use_container_width=True,
                        hide_index=True,
                        height=min(420, 35 * (len(det_df) + 1) + 3),
                    )

                st.download_button(
                    "📥 تحميل أرصدة الآجل (Excel)",
                    data=excel_bytes({"Credit_Balances": bal_df, "Open_Invoices": det_df}),
                    file_name=f"Credit_Balances_{today}.xlsx",
                    mime=xlsx_mime,
                    use_container_width=True,
                    key="dl_credit_balances",
                )
                st.caption(f"ℹ️ الأرصدة محسوبة من كل الفترات بغض النظر عن فلتر التاريخ. المهلة {CREDIT_MAX_DAYS} يوماً من تاريخ الفاتورة.")

        # ---------- باركود Shukran App (العمود AJ) ----------
        with tab_shukran:
            coded = shukran_master_from_sheet(sheets)
            if coded.empty:
                st.info("لا توجد أكواد شكران في العمود AJ من شيت Data.")
            else:
                sk_labels = {
                    r.No: (f"{r.Name} — {r.No}" if str(r.Name) != str(r.No) else str(r.No))
                    for r in coded.itertuples()
                }
                st.caption(f"🎫 {len(coded):,} عميل لديه كود شكران (من جدول العملاء، يشمل من ليس لديهم مبيعات).")
                sk_key = st.selectbox(
                    "🔎 اختر العميل (اكتب للبحث):",
                    list(sk_labels.keys()),
                    format_func=lambda k: sk_labels[k],
                    key="shukran_customer",
                )
                sk = coded[coded["No"] == sk_key].iloc[0]
                sk_no = str(sk["No"])
                sk_code = str(sk["Code"])
                sk_safe = re.sub(r"[^\w\-]+", "_", str(sk["Name"])).strip("_")[:40] or "customer"
                try:
                    components.html(
                        shukran_card_html(sk["Name"], sk_no, sk_code, f"Shukran_{sk_safe}_{sk_code}.png"),
                        height=760,
                        scrolling=False,
                    )
                except ValueError:
                    st.warning(f"⚠️ الكود «{sk_code}» يحتوي رموزاً لا يمكن تحويله إلى QR (فارغ أو طويل جداً).")



# =========================================================
# 10. EXPORT FUNCTION
# =========================================================

def excel_bytes(sheet_map):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, frame in sheet_map.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
    return output.getvalue()


# =========================================================
# 11. FILE UPLOADER
# =========================================================

st.sidebar.header(t["data"])
uploaded = st.sidebar.file_uploader(t["upload"], type=["xlsx", "xls", "xlsb"])

if uploaded is None:
    st.markdown(f"""
    <div class="dashboard-header">
        <div>
            <h1>📊 {t['title']}</h1>
            <p>{t['subtitle']} · Advanced Sales Performance Dashboard</p>
        </div>
        <div class="year-pill">📅 2026</div>
    </div>
    """, unsafe_allow_html=True)
    st.info("👈 ارفع ملف Excel للبدء / Upload your Excel workbook to begin.")
    st.stop()


# =========================================================
# 12. LOAD WORKBOOK
# =========================================================

sheets = load_sheets(uploaded.getvalue(), uploaded.name)
if "__ERROR__" in sheets:
    st.error(sheets["__ERROR__"].iloc[0, 0])
    st.stop()


# =========================================================
# 13. FIND TARGET SHEET
# =========================================================

target_name = next((name for name in sheets if clean_column_name(name) == "target"), None)
if target_name is None:
    st.error("⚠️ لم يتم العثور على شيت Target في الملف.")
    st.stop()

data = parse_target(sheets[target_name])
if data is None or data.empty:
    st.error("⚠️ تعذر قراءة شيت Target. تأكد من وجود أسماء المنتجات Min وSyn في صف العناوين.")
    st.stop()


# =========================================================
# 14. SIDEBAR FILTERS
# =========================================================

page_choice = st.sidebar.radio(
    "📑 " + ("الصفحة" if lang == "ar" else "Page"),
    ["dashboard", "commission"],
    format_func=lambda k: ({"dashboard": "📊 لوحة المبيعات", "commission": "💰 نظام العمولة"} if lang == "ar"
                           else {"dashboard": "📊 Sales dashboard", "commission": "💰 Commission scheme"})[k],
    key="page_choice",
)

years = sorted(data.Year.dropna().unique().tolist())
st.sidebar.header(t["filters"])
year = st.sidebar.selectbox(t["year"], years, index=len(years) - 1)
chosen_products = st.sidebar.multiselect(t["products"], PRODUCTS, default=PRODUCTS)
chosen_quarters = st.sidebar.multiselect(t["quarters"], ["Q1", "Q2", "Q3", "Q4"], default=["Q1", "Q2", "Q3", "Q4"])

if not chosen_products:
    st.warning("⚠️ اختر منتجًا واحدًا على الأقل.")
    st.stop()


# =========================================================
# 15. DASHBOARD HEADER
# =========================================================

st.markdown(f"""
<div class="dashboard-header">
    <div>
        <h1>📊 {t['title']}</h1>
        <p>{t['subtitle']} · Advanced Sales Performance Dashboard</p>
    </div>
    <div class="year-pill">📅 {year}</div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 15b. DOWNLOAD DASHBOARD AS IMAGE (PNG)
# =========================================================

IMAGE_EXPORT_HTML = """
<style>
  html, body { margin:0; padding:0; background:transparent; }
  button {
    width:100%; height:46px; border:0; border-radius:11px; cursor:pointer;
    background:linear-gradient(100deg,#0E9F8E,#0B7F73); color:#fff;
    font-family:Tahoma, Arial, sans-serif; font-size:15px; font-weight:700;
    box-shadow:0 3px 10px rgba(14,159,142,.35);
  }
  button:disabled { opacity:.7; cursor:wait; }
</style>
<button id="dl"></button>
<script>
(function () {
  var LABEL = __LABEL__, BUSY = __BUSY__, DONE = __DONE__, FAIL = __FAIL__, FILE = __FILE__, SEL = __SEL__, MINW = __MINW__;
  var SRCS = [
    "https://cdnjs.cloudflare.com/ajax/libs/html-to-image/1.11.11/html-to-image.min.js",
    "https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js",
    "https://unpkg.com/html-to-image@1.11.11/dist/html-to-image.js"
  ];
  var btn = document.getElementById("dl");
  btn.textContent = LABEL;
  var P = window.parent, pd = P.document;

  function loadLib(i) {
    return new Promise(function (resolve, reject) {
      if (P.htmlToImage) { resolve(); return; }
      if (i >= SRCS.length) { reject(new Error("library")); return; }
      var s = pd.createElement("script");
      s.src = SRCS[i];
      s.onload = function () { P.htmlToImage ? resolve() : loadLib(i + 1).then(resolve, reject); };
      s.onerror = function () { loadLib(i + 1).then(resolve, reject); };
      pd.head.appendChild(s);
    });
  }

  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  btn.addEventListener("click", async function () {
    btn.disabled = true;
    btn.textContent = BUSY;
    var holder = window.frameElement && window.frameElement.closest(
      '[data-testid="stElementContainer"], .element-container'
    );
    var oldDisplay = holder ? holder.style.display : "";
    try {
      await loadLib(0);
      var node = pd.querySelector(SEL) ||
                 pd.querySelector('[data-testid="stMainBlockContainer"]') ||
                 pd.querySelector(".block-container");
      if (!node) { throw new Error("node"); }
      if (holder) { holder.style.display = "none"; }
      await sleep(300);
      var w = Math.max(node.scrollWidth, MINW);
      var h = node.scrollHeight;
      var opts = {
        backgroundColor: "#F1F5F9",
        pixelRatio: Math.min(2, 12000 / h),
        cacheBust: true,
        width: w,
        height: h,
        style: {
          width: w + "px",
          maxWidth: w + "px",
          transform: "none"
        },
        filter: function (n) { return !(n.tagName === "IFRAME"); }
      };
      var blob;
      try {
        blob = await P.htmlToImage.toBlob(node, opts);
      } catch (e1) {
        opts.skipFonts = true;
        blob = await P.htmlToImage.toBlob(node, opts);
      }
      if (!blob) { throw new Error("blob"); }
      var url = P.URL.createObjectURL(blob);
      var a = pd.createElement("a");
      a.href = url; a.download = FILE;
      pd.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { P.URL.revokeObjectURL(url); }, 5000);
      btn.textContent = DONE;
    } catch (err) {
      btn.textContent = FAIL;
    } finally {
      if (holder) { holder.style.display = oldDisplay; }
      setTimeout(function () { btn.textContent = LABEL; btn.disabled = false; }, 2800);
    }
  });
})();
</script>
"""

_export_labels = {
    "ar": ("📸 تحميل اللوحة كاملة (صورة PNG)", "⏳ جارٍ إنشاء الصورة...", "✅ تم تحميل الصورة", "⚠️ تعذّر إنشاء الصورة"),
    "en": ("📸 Download full dashboard (PNG)", "⏳ Creating image...", "✅ Image downloaded", "⚠️ Could not create image"),
}[lang]

def image_button_html(selector, file_name, label=None, min_w=0):
    """زر تحميل صورة PNG لعنصر في الصفحة (selector) بمكتبة html-to-image."""
    return (
        IMAGE_EXPORT_HTML
        .replace("__LABEL__", json.dumps(label or _export_labels[0]))
        .replace("__BUSY__", json.dumps(_export_labels[1]))
        .replace("__DONE__", json.dumps(_export_labels[2]))
        .replace("__FAIL__", json.dumps(_export_labels[3]))
        .replace("__FILE__", json.dumps(file_name))
        .replace("__SEL__", json.dumps(selector))
        .replace("__MINW__", json.dumps(int(min_w)))
    )


components.html(
    image_button_html('[data-testid="stMainBlockContainer"]', f"Sales_Dashboard_{year}.png", None, 1200),
    height=54,
)


# =========================================================
# 16. TARGET DATA FILTERING
# =========================================================

year_data = data[(data.Year == year) & data.Product.isin(chosen_products)].copy()
filtered = year_data[year_data.Quarter.isin(chosen_quarters)].copy()

# الأشهر التي لا توجد بها مبيعات (إجازة)
HOLIDAY_MONTHS = find_holiday_months(year_data)

# كراتين المنتجات من شيت Data (لمربعات تحليل الشهر)
carton_df, carton_error = product_cartons_from_sheet(sheets)

PL_EXPORT_JS = """
(function () {
  var LABEL = __LABEL__, LABEL2 = __LABEL2__, BUSY = __BUSY__, DONE = __DONE__, FAIL = __FAIL__, FILE = __FILE__;
  var SRCS = [
    "https://cdnjs.cloudflare.com/ajax/libs/html-to-image/1.11.11/html-to-image.min.js",
    "https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js",
    "https://unpkg.com/html-to-image@1.11.11/dist/html-to-image.js"
  ];
  var btn = document.getElementById("dl"), btn2 = document.getElementById("dl2"), sheet = document.getElementById("sheet"), wrap = document.getElementById("wrap");
  btn.textContent = LABEL; btn2.textContent = LABEL2;
  function fit() {
    try { if (window.frameElement) { window.frameElement.style.height = (wrap.getBoundingClientRect().height + 6) + "px"; } } catch (e) {}
  }
  fit();
  if (window.ResizeObserver) { new ResizeObserver(fit).observe(wrap); }
  window.addEventListener("load", fit); window.addEventListener("resize", fit);
  function loadLib(i) {
    return new Promise(function (resolve, reject) {
      if (window.htmlToImage) { resolve(); return; }
      if (i >= SRCS.length) { reject(new Error("library")); return; }
      var s = document.createElement("script"); s.src = SRCS[i];
      s.onload = function () { window.htmlToImage ? resolve() : loadLib(i + 1).then(resolve, reject); };
      s.onerror = function () { loadLib(i + 1).then(resolve, reject); };
      document.head.appendChild(s);
    });
  }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function timeout(p, ms) { return Promise.race([p, new Promise(function (_, rej) { setTimeout(function () { rej(new Error("timeout")); }, ms); })]); }

  // نسخة تصدير مستقلة بعرض ثابت: الأصناف المطلوبة فقط، الكميات نصاً، بلا أزرار
  function buildStage(mode) {
    var stage = document.createElement("div");
    stage.style.cssText = "position:fixed;left:-10000px;top:0;width:760px;background:#fff;";
    if (mode === "doc" && window.__plDocNode) {
      var dn = window.__plDocNode(); stage.appendChild(dn); document.body.appendChild(stage);
      return { stage: stage, node: dn };
    }
    var any = mode === "list" ? false : (window.__plRecalc ? window.__plRecalc() > 0 : false);
    var c = sheet.cloneNode(true);
    c.style.width = "760px"; c.style.maxWidth = "760px";
    var rm = c.querySelectorAll(".chips, #clr, .bar2 label, .seg, #off, #docprev");
    rm.forEach(function (n) { n.remove(); });
    c.querySelectorAll(".qi").forEach(function (n) { n.remove(); });
    c.querySelectorAll(".qv").forEach(function (n) { n.style.display = "inline"; });
    var cu = c.querySelector("#cust"), bar = c.querySelector(".bar2");
    if (cu && bar && mode !== "list") {
      if (cu.value) { var sp = document.createElement("div"); sp.textContent = (document.querySelector(".bar2 label") ? document.querySelector(".bar2 label").textContent + " " : "") + cu.value; sp.style.cssText = "font-weight:800;font-size:15px;color:#0B2545;"; bar.replaceWith(sp); }
      else { bar.remove(); }
    }
    c.querySelectorAll("tbody tr").forEach(function (tr) {
      tr.style.display = "";
      if (any && tr.classList.contains("nq")) { tr.remove(); }
    });
    c.querySelectorAll(".hx").forEach(function (n) { n.remove(); });
    c.querySelectorAll("tbody tr.mh").forEach(function (tr) { tr.remove(); });
    var rowsAll = Array.prototype.slice.call(c.querySelectorAll("tbody tr"));
    rowsAll.forEach(function (tr, k) {
      if (tr.classList.contains("cat")) { var nx = rowsAll[k + 1]; if (!nx || nx.classList.contains("cat")) { tr.remove(); } }
    });
    if (mode === "list") {
      // قائمة أسعار كاملة بلا كميات: بدون عمودي الكمية والإجمالي ولا ملخص ولا اسم العميل
      c.querySelectorAll("tr").forEach(function (tr) {
        if (tr.classList.contains("cat")) { var td = tr.querySelector("td"); td.setAttribute("colspan", "7"); var cc = tr.querySelector(".cc"); if (cc) cc.remove(); }
        else { var cs = tr.children; if (cs.length >= 9) { cs[8].remove(); cs[7].remove(); } }
      });
      c.querySelectorAll(".sum, .sumline, .bar2").forEach(function (n) { n.remove(); });
      c.querySelectorAll("tr.hasq td").forEach(function (td) { td.style.background = "transparent"; });
    }
    stage.appendChild(c); document.body.appendChild(stage);
    return { stage: stage, node: c };
  }

  async function run(b, label, mode) {
    btn.disabled = true; btn2.disabled = true; b.textContent = BUSY;
    var st = null;
    try {
      await timeout(loadLib(0), 15000);
      st = buildStage(mode);
      await sleep(300);
      var h = st.node.offsetHeight, ratio = Math.max(1, Math.min(2, 12000 / h));
      var opts = { backgroundColor: "#FFFFFF", pixelRatio: ratio, cacheBust: true, width: 760, height: h,
                   style: { margin: "0", position: "static", left: "0", top: "0" } };
      var blob;
      try { blob = await timeout(window.htmlToImage.toBlob(st.node, opts), 30000); }
      catch (e1) { opts.skipFonts = true; opts.pixelRatio = 1; blob = await timeout(window.htmlToImage.toBlob(st.node, opts), 30000); }
      if (!blob) { throw new Error("blob"); }
      var P = window.parent, pd = P.document, url = P.URL.createObjectURL(blob), a = pd.createElement("a");
      a.href = url; a.download = (mode === "doc" && window.__plDocName) ? window.__plDocName() : ((mode === "list" ? "PriceList_" : "Quotation_") + FILE.replace(/^[A-Za-z]+_/, "")); pd.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { P.URL.revokeObjectURL(url); }, 5000);
      b.textContent = DONE;
    } catch (err) {
      b.textContent = FAIL;
    } finally {
      if (st) { st.stage.remove(); }
      fit();
      setTimeout(function () { b.textContent = label; btn.disabled = false; btn2.disabled = false; }, 2800);
    }
  }
  btn.addEventListener("click", function () { run(btn, LABEL, "doc"); });
  btn2.addEventListener("click", function () { run(btn2, LABEL2, "list"); });
})();
"""


# =========================================================
# 15c. COMMISSION PAGE — نظام عمولة الريتيل VSM 2026
# =========================================================

CM_PACKS = [
    # (المفتاح، الفئة للإنجاز، الاسم عربي، الاسم إنجليزي، العبوة، المعدلات لكل شريحة)
    ("pcmo_syn", "Syn", "PCMO سنثتيك / نصف تخليقي", "PCMO Semi & synthetic", "All", [5, 11, 13, 14, 16]),
    ("pcmo_min24", "Min", "PCMO معدني", "PCMO mineral", "24×1", [4, 7, 9, 10, 12]),
    ("pcmo_min12", "Min", "PCMO معدني", "PCMO mineral", "12×1", [2, 4, 5, 5.5, 6]),
    ("hdmo5", "DEO", "HDMO ديزل", "HDMO Diesel", "6×5 L", [2, 5, 7, 8, 9]),
    ("hdmo4", "DEO", "HDMO ديزل", "HDMO Diesel", "6×4 L", [2, 4, 6, 7, 8]),
    ("fluids", "Fluids", "سوائل أخرى", "Other fluids", "All", [2, 5, 7, 8, 9]),
]
CM_EDGES = [85, 100, 111, 131, 140]
CM_BRACKETS = ["85–<100%", "100–<111%", "111–<131%", "131–<140%", "≥140%"]
CM_ADD_BRACKETS = [(105, 0, "<105%"), (120, 5, "105–<120%"), (140, 8, "120–<140%"), (150, 10, "140–<150%"), (10 ** 9, 15, "≥150%")]
CM_PRIZES = (1500, 1000)


def cm_bracket(ach):
    """رقم الشريحة (0..4) حسب نسبة الإنجاز، أو None إن كانت أقل من 85%."""
    if ach is None or pd.isna(ach) or ach < CM_EDGES[0]:
        return None
    idx = 0
    for k, e in enumerate(CM_EDGES):
        if ach >= e:
            idx = k
    return idx


def cm_kpi_overdue(amount):
    if amount <= 0:
        return 0, "No OD"
    if amount < 5001:
        return -10, "> SAR 0 & < SAR 5,001"
    if amount < 15001:
        return -15, "≥ SAR 5,001 & < SAR 15,001"
    if amount < 30001:
        return -20, "≥ SAR 15,001 & < SAR 30,001"
    return -30, "≥ SAR 30,001"


def cm_kpi_active(n):
    if n >= 50:
        return 0, "50+"
    if n >= 30:
        return -5, "30 – 49"
    if n >= 20:
        return -10, "20 – 29"
    return -15, "< 20"


def cm_money(v):
    return f"{v:,.2f}"


CM_CSS = """
<style>
.cm-wrap { direction:__DIR__; }
.cm-kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin:6px 0 14px; }
@media (max-width:760px){ .cm-kpis { grid-template-columns:repeat(2,1fr); } }
.cm-k { background:#fff; border:1px solid #D9E2EC; border-top:4px solid var(--c); border-radius:14px; padding:12px 14px; box-shadow:0 2px 10px rgba(11,37,69,.06); }
.cm-k .l { font-size:.74rem; font-weight:700; color:#52637A; }
.cm-k .v { font-size:1.5rem; font-weight:800; color:#0B2545; direction:ltr; margin-top:2px; font-variant-numeric:tabular-nums; }
.cm-k .s { font-size:.7rem; color:#7A8AA0; margin-top:2px; }
.cm-k.big { background:linear-gradient(135deg,#0B2545,#13315C); border-top-color:#0E9F8E; }
.cm-k.big .l, .cm-k.big .s { color:#B9C6D8; } .cm-k.big .v { color:#fff; }
.cm-h { background:#0B2545; color:#fff; border-radius:12px; padding:10px 14px; font-weight:800; margin:18px 0 10px; font-size:.98rem; }
.cm-h small { font-weight:600; opacity:.8; margin-inline-start:8px; font-size:.74rem; }
.cm-tbl { width:100%; border-collapse:collapse; font-size:.82rem; background:#fff; border:1px solid #D9E2EC; border-radius:12px; overflow:hidden; }
.cm-tbl th { background:#EAF0F7; color:#0B2545; padding:8px 6px; font-weight:800; text-align:center; font-size:.74rem; }
.cm-tbl td { padding:8px 6px; text-align:center; border-top:1px solid #EDF2F7; color:#0F2540; }
.cm-tbl td.n { font-variant-numeric:tabular-nums; direction:ltr; }
.cm-tbl td:first-child, .cm-tbl th:first-child { text-align:start; font-weight:700; }
.cm-tbl tr.tot td { background:#0B2545; color:#fff; font-weight:800; }
.cm-tbl td.hit { background:#DCFCE7; color:#14532D; font-weight:800; }
.cm-tbl td.rowhit { background:#FEF3C7; }
.cm-badge { display:inline-block; padding:2px 9px; border-radius:99px; font-size:.7rem; font-weight:800; }
.cm-ok { background:#DCFCE7; color:#166534; } .cm-no { background:#FEE2E2; color:#991B1B; } .cm-mid { background:#FEF3C7; color:#92400E; }
.cm-scroll { overflow-x:auto; }
.cm-card { background:#fff; border:1px solid #D9E2EC; border-radius:14px; padding:12px 14px; margin-bottom:10px; }
.cm-card .t { font-weight:800; color:#0B2545; margin-bottom:6px; }
.cm-row { display:flex; justify-content:space-between; gap:8px; padding:5px 0; border-top:1px dashed #E2E8F0; font-size:.82rem; }
.cm-row:first-of-type { border-top:0; } .cm-row b { direction:ltr; color:#0B2545; }
.cm-note { font-size:.74rem; color:#52637A; line-height:1.6; }
.cm-prize { display:flex; gap:10px; }
.cm-prize div { flex:1; text-align:center; border-radius:12px; padding:10px; font-weight:800; color:#fff; }
</style>
""".replace("__DIR__", "rtl" if lang == "ar" else "ltr")


def commission_page():
    tr_ = lambda ar, en: ar if lang == "ar" else en
    st.markdown(CM_CSS, unsafe_allow_html=True)
    st.markdown(
        f'<div class="cm-h" style="margin-top:4px">💰 {tr_("نظام عمولة الريتيل VSM 2026", "Retail VSM Commission Scheme 2026")}'
        f'<small>{tr_("ساري من يناير 2026 · شهري", "Effective Jan 2026 · monthly")}</small></div>',
        unsafe_allow_html=True,
    )

    yd = data[data.Year == year]
    avail = [m for m in MONTHS if yd[(yd.Month == m)]["Actual"].notna().any() and yd[(yd.Month == m)]["Actual"].fillna(0).sum() > 0]
    if not avail:
        st.warning(tr_("لا توجد مبيعات فعلية في شيت Target لهذه السنة.", "No actual sales in the Target sheet for this year."))
        return
    c1, c2 = st.columns([1, 2])
    with c1:
        month_c = st.selectbox(tr_("الشهر", "Month"), avail, index=len(avail) - 1, key="cm_month")
    with c2:
        add_base = st.radio(
            tr_("الحافز الإضافي يُحسب على", "Additional incentive applies to"),
            ["all", "syn"],
            format_func=lambda k: tr_("عمولة PCMO سنثتيك فقط", "PCMO synthetic commission only") if k == "syn" else tr_("إجمالي العمولة الأساسية", "Total primary commission"),
            horizontal=True, key="cm_add_base",
        )
    month_n = MONTHS.index(month_c) + 1

    # ---------- الأهداف والإنجاز بالطن لكل فئة ----------
    mt = yd[yd.Month == month_c].set_index("Product")
    tgt = {p: float(mt["Target"].get(p, np.nan)) if p in mt.index else np.nan for p in PRODUCTS}
    act = {p: float(mt["Actual"].get(p, np.nan)) if p in mt.index else np.nan for p in PRODUCTS}
    ach = {p: (act[p] / tgt[p] * 100 if pd.notna(act[p]) and pd.notna(tgt[p]) and tgt[p] > 0 else np.nan) for p in PRODUCTS}
    tot_t, tot_a = np.nansum(list(tgt.values())), np.nansum(list(act.values()))
    tot_ach = tot_a / tot_t * 100 if tot_t > 0 else np.nan

    # ---------- كراتين كل عبوة (أعمدة Data) ----------
    if carton_df is None:
        st.error(carton_error or "تعذّر قراءة كراتين المنتجات من شيت Data.")
        return
    sub = carton_df[(carton_df["Year"] == int(year)) & (carton_df["Month_Num"] == month_n)]

    letters = CARTON_COL_LETTERS
    with st.expander(tr_("⚙️ ربط أعمدة الشيت بعبوات العمولة (للتأكد)", "⚙️ Map sheet columns to commission packs")):
        st.caption(tr_("تُحدَّد العبوة تلقائياً من عنوان كل عمود في شيت Data (مثل Min(24×1) وHDMO(6×5L))، ويمكنك تعديلها هنا.",
                       "The pack is detected from each column header in the Data sheet (e.g. Min(24×1), HDMO(6×5L)); you can override it here."))
        m1, m2, m3, m4 = st.columns(4)
        opt_min = {"pcmo_min24": "24×1", "pcmo_min12": "12×1"}
        opt_deo = {"hdmo5": "6×5 L", "hdmo4": "6×4 L"}
        def guess(col, opts, default_i):
            """العبوة من عنوان العمود (مثل Min(24×1) أو HDMO(6×5L))، وإلا الترتيب الافتراضي."""
            h = CARTON_COL_HEADERS.get(col, "").lower().replace("×", "x").replace(" ", "")
            for k_, label in opts.items():
                if label.lower().replace("×", "x").replace(" ", "") in h:
                    return list(opts).index(k_)
            return default_i

        pmap = {}
        for cname, box, opts, di, kk in [("Min__0", m1, opt_min, 0, "cm_min0"), ("Min__1", m2, opt_min, 1, "cm_min1"),
                                         ("DEO__0", m3, opt_deo, 0, "cm_deo0"), ("DEO__1", m4, opt_deo, 1, "cm_deo1")]:
            gi = guess(cname, opts, di)
            pmap[cname] = box.selectbox(
                f"{CARTON_COL_HEADERS.get(cname, cname)} · {letters.get(cname, '')}", list(opts), format_func=opts.get,
                index=gi, key=f"{kk}_{gi}",
            )

    def ctn(col):
        return float(sub[col].sum(min_count=1)) if col in sub.columns and sub[col].notna().any() else 0.0

    cartons = {k: 0.0 for k, *_ in CM_PACKS}
    cartons["pcmo_syn"] = float(sub["Syn"].sum(min_count=1)) if "Syn" in sub.columns and sub["Syn"].notna().any() else 0.0
    cartons["fluids"] = float(sub["Fluids"].sum(min_count=1)) if "Fluids" in sub.columns and sub["Fluids"].notna().any() else 0.0
    for col, key_ in pmap.items():
        cartons[key_] += ctn(col)

    # ---------- العمولة الأساسية ----------
    rows, prim_total, syn_comm = [], 0.0, 0.0
    for key_, cat, ar_n, en_n, pack, rates in CM_PACKS:
        a = ach.get(cat, np.nan)
        b = cm_bracket(a)
        rate = rates[b] if b is not None else 0.0
        comm = cartons[key_] * rate
        prim_total += comm
        if key_ == "pcmo_syn":
            syn_comm = comm
        rows.append((key_, cat, ar_n, en_n, pack, rates, cartons[key_], a, b, rate, comm))

    # ---------- الحافز الإضافي ----------
    syn_a = ach.get("Syn", np.nan)
    add_pct, add_lbl = 0, "<105%"
    if pd.notna(syn_a):
        for edge, pct_, lbl in CM_ADD_BRACKETS:
            if syn_a < edge:
                add_pct, add_lbl = pct_, lbl
                break
    cond_ok = pd.notna(tot_ach) and tot_ach >= 85
    add_base_val = syn_comm if add_base == "syn" else prim_total
    add_amount = add_base_val * add_pct / 100 if cond_ok else 0.0
    grand = prim_total + add_amount

    # ---------- KPI Factor ----------
    daily_all, _err = daily_data_from_sheet(sheets)
    od_amount, n_active = 0.0, 0
    if daily_all is not None and not daily_all.empty:
        inv_all, _ = build_customer_tables(daily_all)
        month_end = (pd.Timestamp(int(year), month_n, 1) + pd.offsets.MonthEnd(0)).normalize()
        asof = min(month_end, pd.Timestamp(datetime.now(timezone(timedelta(hours=3))).date()))
        dinv = inv_all[(inv_all["Debt"] > 0.005) & (inv_all["Date"].dt.normalize() <= asof)].copy()
        if not dinv.empty:
            age = (asof - dinv["Date"].dt.normalize()).dt.days
            od_amount = float(dinv.loc[age > CREDIT_MAX_DAYS, "Debt"].sum())
        mv = daily_all[(daily_all["Year"] == int(year)) & (daily_all["Month_Num"] == month_n)]
        if not mv.empty:
            _, cust_m = build_customer_tables(mv, daily_all)
            n_active = int(len(cust_m))
    s_target = 100 if cond_ok else 0
    s_od, od_lbl = cm_kpi_overdue(od_amount)
    s_ac, ac_lbl = cm_kpi_active(n_active)
    kpi = max(0, s_target + s_od + s_ac)

    # ---------- بطاقات الملخص ----------
    st.markdown(
        '<div class="cm-wrap"><div class="cm-kpis">'
        f'<div class="cm-k big" style="--c:#0E9F8E"><div class="l">{tr_("إجمالي العمولة", "Total commission")} · {month_c}</div><div class="v">{cm_money(grand)}</div><div class="s">SAR</div></div>'
        f'<div class="cm-k" style="--c:#1E3A8A"><div class="l">{tr_("العمولة الأساسية", "Primary commission")}</div><div class="v">{cm_money(prim_total)}</div><div class="s">SAR</div></div>'
        f'<div class="cm-k" style="--c:#F59E0B"><div class="l">{tr_("الحافز الإضافي", "Additional incentive")}</div><div class="v">{cm_money(add_amount)}</div><div class="s">+{add_pct}% · {add_lbl}</div></div>'
        f'<div class="cm-k" style="--c:#16A34A"><div class="l">KPI Factor</div><div class="v">{kpi}%</div><div class="s">{tr_("إنجاز الإجمالي", "Total achievement")}: {tot_ach:.1f}%</div></div>'
        "</div></div>",
        unsafe_allow_html=True,
    )
    if not cond_ok:
        st.warning(tr_("⚠️ إنجاز الإجمالي أقل من 85% — لا يُمنح الحافز الإضافي ويُحتسب هدف الـ KPI بصفر.",
                       "⚠️ Total achievement is below 85% — no additional incentive and the KPI target score is 0."))

    # ---------- 1) العمولة الأساسية ----------
    st.markdown(f'<div class="cm-h">1️⃣ {tr_("عمولة المبيعات الأساسية", "Primary sales commission")}<small>{tr_("ريال لكل كرتون مباع", "SAR per carton sold")}</small></div>', unsafe_allow_html=True)
    body = []
    for key_, cat, ar_n, en_n, pack, rates, cn, a, b, rate, comm in rows:
        cells = "".join(f'<td class="n{" hit" if b == k else ""}">{r:g}</td>' for k, r in enumerate(rates))
        a_txt = "—" if pd.isna(a) else f"{a:.1f}%"
        badge = "cm-ok" if b is not None else "cm-no"
        body.append(
            f"<tr><td>{tr_(ar_n, en_n)}</td><td>{pack}</td><td class='n'>{cn:,.0f}</td>"
            f"<td><span class='cm-badge {badge}'>{a_txt}</span></td>{cells}"
            f"<td class='n'><b>{rate:g}</b></td><td class='n'><b>{cm_money(comm)}</b></td></tr>"
        )
    heads = "".join(f"<th>{lb}</th>" for lb in CM_BRACKETS)
    st.markdown(
        '<div class="cm-wrap cm-scroll"><table class="cm-tbl"><thead><tr>'
        f'<th>{tr_("الفئة", "Category")}</th><th>{tr_("العبوة", "Pack")}</th><th>{tr_("الكراتين", "Cartons")}</th><th>{tr_("الإنجاز", "Achv.")}</th>{heads}'
        f'<th>{tr_("المعدل", "Rate")}</th><th>{tr_("العمولة (SAR)", "Commission (SAR)")}</th></tr></thead><tbody>'
        + "".join(body)
        + f'<tr class="tot"><td colspan="{4 + len(CM_BRACKETS) + 1}">{tr_("إجمالي العمولة الأساسية", "Total primary commission")}</td><td class="n">{cm_money(prim_total)}</td></tr>'
        "</tbody></table></div>",
        unsafe_allow_html=True,
    )
    st.caption(tr_("الإنجاز لكل فئة = الفعلي ÷ المستهدف بالطن من شيت Target لنفس الشهر. أقل من 85% = بدون عمولة.",
                   "Category achievement = actual ÷ target in MT from the Target sheet for the same month. Below 85% = no commission."))

    # إنجاز الفئات بالطن
    ach_rows = "".join(
        f"<tr><td>{p}</td><td class='n'>{tgt[p]:,.2f}</td><td class='n'>{act[p]:,.2f}</td>"
        f"<td><span class='cm-badge {'cm-ok' if pd.notna(ach[p]) and ach[p] >= 85 else 'cm-no'}'>{'—' if pd.isna(ach[p]) else f'{ach[p]:.1f}%'}</span></td></tr>"
        for p in PRODUCTS
    )
    st.markdown(
        '<div class="cm-wrap cm-scroll"><table class="cm-tbl"><thead><tr>'
        f'<th>{tr_("المنتج", "Product")}</th><th>{tr_("المستهدف (طن)", "Target (MT)")}</th><th>{tr_("الفعلي (طن)", "Actual (MT)")}</th><th>{tr_("الإنجاز", "Achv.")}</th></tr></thead><tbody>'
        + ach_rows
        + f'<tr class="tot"><td>{tr_("الإجمالي", "Total")}</td><td class="n">{tot_t:,.2f}</td><td class="n">{tot_a:,.2f}</td><td>{"—" if pd.isna(tot_ach) else f"{tot_ach:.1f}%"}</td></tr>'
        "</tbody></table></div>",
        unsafe_allow_html=True,
    )


    # ---------- تفاصيل أعمدة Min / DEO في شيت Data ----------
    st.markdown(f'<div class="cm-h">🔎 {tr_("تفاصيل أعمدة المنتجات في شيت Data", "Product columns in the Data sheet")}<small>{tr_("للتحقق من عبوة كل عمود", "to verify each column pack")}</small></div>', unsafe_allow_html=True)
    col_defs = [("Min__0", pmap["Min__0"]), ("Min__1", pmap["Min__1"]), ("DEO__0", pmap["DEO__0"]), ("DEO__1", pmap["DEO__1"])]
    pack_name = {k: f"{tr_(an, en)} {pk}" for k, _c, an, en, pk, _r in CM_PACKS}
    drows = []
    for col, key_ in col_defs:
        if col in sub.columns:
            nz = sub[sub[col].fillna(0) != 0]
            drows.append((col, key_, len(nz), float(nz[col].sum())))
        else:
            drows.append((col, key_, 0, 0.0))
    st.markdown(
        '<div class="cm-wrap cm-scroll"><table class="cm-tbl"><thead><tr>'
        f'<th>{tr_("العمود", "Column")}</th><th>{tr_("العنوان في الشيت", "Sheet header")}</th><th>{tr_("العبوة المختارة", "Mapped pack")}</th><th>{tr_("عدد الفواتير", "Invoices")}</th><th>{tr_("الكراتين", "Cartons")}</th></tr></thead><tbody>'
        + "".join(
            f"<tr><td>{letters.get(c, '—')}</td><td>{html.escape(CARTON_COL_HEADERS.get(c, '—'))}</td><td>{pack_name.get(k, k)}</td><td class='n'>{n_}</td><td class='n'><b>{v:,.0f}</b></td></tr>"
            for c, k, n_, v in drows
        )
        + "</tbody></table></div>",
        unsafe_allow_html=True,
    )
    pick_col = st.selectbox(
        tr_("عرض فواتير عمود", "Show invoices of column"),
        [c for c, *_ in drows], format_func=lambda c: f"{letters.get(c, '')} · {pack_name.get(dict(col_defs)[c], '')}",
        key="cm_col_pick",
    )
    if pick_col in sub.columns:
        dd = sub[sub[pick_col].fillna(0) != 0].copy()
        if dd.empty:
            st.caption(tr_("لا توجد كميات في هذا العمود خلال الشهر.", "No quantities in this column for the month."))
        else:
            dd = dd.sort_values("Parsed_Date")
            show = pd.DataFrame({
                tr_("التاريخ", "Date"): dd["Parsed_Date"].dt.strftime("%Y-%m-%d"),
                tr_("الفاتورة", "Invoice"): dd["Invoice_No"].astype(str),
                tr_("العميل", "Customer"): dd["Customer_Name"].astype(str),
                tr_("الكراتين", "Cartons"): dd[pick_col],
            })
            st.dataframe(show, use_container_width=True, hide_index=True, height=min(360, 36 * (len(show) + 1) + 3))

    # ---------- 2) KPI Factor ----------
    st.markdown(f'<div class="cm-h">2️⃣ KPI Factor<small>{tr_("مجموع نقاط 3 محاور", "Sum of 3 topic scores")}</small></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="cm-wrap cm-scroll"><table class="cm-tbl"><thead><tr>'
        f'<th>{tr_("المحور", "Topic")}</th><th>{tr_("القيمة الحالية", "Current value")}</th><th>{tr_("الشريحة", "Criteria")}</th><th>{tr_("النقاط", "Rate %")}</th></tr></thead><tbody>'
        f'<tr><td>{tr_("تحقيق الهدف (85% فأكثر من إجمالي الطن)", "Target achieving (≥85% of total MT)")}</td><td class="n">{"—" if pd.isna(tot_ach) else f"{tot_ach:.1f}%"}</td><td>{"85% and above" if cond_ok else "Below 85%"}</td><td class="n"><b>{s_target}%</b></td></tr>'
        f'<tr><td>{tr_("متأخرات العملاء الآجل (أكثر من 30 يوماً)", "Overdue for credit customers (>30 days)")}</td><td class="n">{od_amount:,.2f} SAR</td><td>{od_lbl}</td><td class="n"><b>{s_od}%</b></td></tr>'
        f'<tr><td>{tr_("العملاء النشطون (اشتروا في نفس الشهر)", "Active customers (bought in the month)")}</td><td class="n">{n_active}</td><td>{ac_lbl}</td><td class="n"><b>{s_ac}%</b></td></tr>'
        f'<tr class="tot"><td colspan="3">KPI Factor</td><td class="n">{kpi}%</td></tr>'
        "</tbody></table></div>",
        unsafe_allow_html=True,
    )
    st.caption(tr_("المتأخرات = رصيد الفواتير الآجلة غير المسدّدة التي مضى على تاريخها أكثر من 30 يوماً حتى نهاية الشهر (أو اليوم للشهر الحالي).",
                   "Overdue = unpaid credit invoices older than 30 days as of month end (or today for the current month)."))

    # ---------- 3) الحافز الإضافي ----------
    st.markdown(f'<div class="cm-h">3️⃣ {tr_("حافز إضافي — PCMO سنثتيك", "Additional incentive — PCMO synthetic")}<small>{tr_("زيادة % على العمولة الأساسية", "% uplift on primary commission")}</small></div>', unsafe_allow_html=True)
    add_cells = "".join(
        f'<td class="n{" hit" if (pd.notna(syn_a) and lbl == add_lbl) else ""}">{lbl}<br><b>+{p_}%</b></td>' for _, p_, lbl in CM_ADD_BRACKETS
    )
    st.markdown(
        '<div class="cm-wrap cm-scroll"><table class="cm-tbl"><thead><tr>'
        f'<th>{tr_("إنجاز السنثتيك", "Synthetic achv.")}</th>' + "".join(f"<th>{i + 1}</th>" for i in range(len(CM_ADD_BRACKETS))) + "</tr></thead><tbody>"
        f'<tr><td>{"—" if pd.isna(syn_a) else f"{syn_a:.1f}%"}</td>{add_cells}</tr></tbody></table></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="cm-wrap"><div class="cm-card">'
        f'<div class="cm-row"><span>{tr_("شرط الاستحقاق: إجمالي الإنجاز ≥ 85%", "Condition: total achievement ≥ 85%")}</span><b>{"✅" if cond_ok else "❌"}</b></div>'
        f'<div class="cm-row"><span>{tr_("قاعدة الحساب", "Calculation base")}</span><b>{cm_money(add_base_val)}</b></div>'
        f'<div class="cm-row"><span>{tr_("نسبة الحافز", "Uplift rate")}</span><b>+{add_pct if cond_ok else 0}%</b></div>'
        f'<div class="cm-row"><span>{tr_("الحافز الإضافي", "Additional incentive")}</span><b>{cm_money(add_amount)} SAR</b></div>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    # ---------- كشف العمولة كصورة ----------
    st.markdown(f'<div class="cm-h">📸 {tr_("كشف العمولة للتنزيل كصورة", "Commission statement (image)")}</div>', unsafe_allow_html=True)
    esc = html.escape
    sheet_rows = "".join(
        f"<tr><td class='tx'>{esc(tr_(ar_n, en_n))} · {esc(pack)}</td><td class='n'>{cn:,.0f}</td>"
        f"<td class='n'>{'—' if pd.isna(a) else f'{a:.1f}%'}</td><td class='n'>{rate:g}</td><td class='n'><b>{cm_money(comm)}</b></td></tr>"
        for _k, _c, ar_n, en_n, pack, _r, cn, a, _b, rate, comm in rows
    )
    issued = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%d %H:%M")
    extra_css = """
#sheet { padding:18px 16px 12px; }
.ks { display:grid; grid-template-columns:repeat(2,1fr); gap:8px; margin:12px 0; }
.kc { border:1px solid #D9E2EC; border-top:4px solid #0E9F8E; border-radius:12px; padding:9px 12px; }
.kc .l { font-size:12px; font-weight:700; color:#52637A; } .kc .v { font-size:20px; font-weight:800; color:#0B2545; direction:ltr; text-align:start; }
.kc.big { background:#0B2545; border-top-color:#0E9F8E; } .kc.big .l { color:#B9C6D8; } .kc.big .v { color:#fff; }
table.cs { width:100%; border-collapse:collapse; margin:8px 0 12px; font-size:12.5px; }
table.cs th { background:#0B2545; color:#fff; padding:8px 6px; font-size:12px; }
table.cs td { padding:7px 6px; border-bottom:1px solid #EDF2F7; text-align:center; }
table.cs td.tx { text-align:start; font-weight:700; } table.cs td.n { direction:ltr; }
table.cs tr.tt td { background:#EAF0F7; font-weight:800; color:#0B2545; }
.sec { font-weight:800; color:#0B2545; margin:10px 0 4px; font-size:13.5px; border-inline-start:4px solid #0E9F8E; padding-inline-start:8px; }
.ln { display:flex; justify-content:space-between; padding:5px 2px; border-bottom:1px dashed #E2E8F0; font-size:12.5px; } .ln b { direction:ltr; color:#0B2545; }
"""
    js_x = (
        PL_EXPORT_JS.replace("__LABEL2__", json.dumps(""))
        .replace("__LABEL__", json.dumps(tr_("📸 تنزيل كشف العمولة (PNG)", "📸 Download commission statement (PNG)")))
        .replace("__BUSY__", json.dumps("⏳ ..."))
        .replace("__DONE__", json.dumps("✅ OK"))
        .replace("__FAIL__", json.dumps("⚠️"))
        .replace("__FILE__", json.dumps(f"Commission_{year}_{month_c}.png"))
    )
    sheet_html = (
        f"<!doctype html><html dir='{'rtl' if lang == 'ar' else 'ltr'}' lang='{lang}'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<style>{STATEMENT_CSS}{extra_css}</style></head><body><div id='wrap'><div id='sheet'>"
        "<div class='lh'>"
        f"<div class='ar'>{esc(COMPANY_AR)}</div><img alt='logo' src='data:image/png;base64,{LOGO_B64}'><div class='en'>{esc(COMPANY_EN)}</div></div>"
        f"<div class='title'><b>{tr_('كشف عمولة الريتيل VSM', 'Retail VSM commission statement')} · {month_c} {year}</b><span>{issued}</span></div>"
        "<div class='ks'>"
        f"<div class='kc big'><div class='l'>{tr_('إجمالي العمولة (SAR)', 'Total commission (SAR)')}</div><div class='v'>{cm_money(grand)}</div></div>"
        f"<div class='kc'><div class='l'>{tr_('العمولة الأساسية (SAR)', 'Primary (SAR)')}</div><div class='v'>{cm_money(prim_total)}</div></div>"
        f"<div class='kc'><div class='l'>{tr_('الحافز الإضافي (SAR)', 'Additional (SAR)')}</div><div class='v'>{cm_money(add_amount)}</div></div>"
        f"<div class='kc'><div class='l'>KPI Factor</div><div class='v'>{kpi}%</div></div></div>"
        f"<div class='sec'>1) {tr_('العمولة الأساسية', 'Primary commission')}</div>"
        "<table class='cs'><thead><tr>"
        f"<th>{tr_('الفئة · العبوة', 'Category · pack')}</th><th>{tr_('الكراتين', 'Cartons')}</th><th>{tr_('الإنجاز', 'Achv.')}</th><th>{tr_('المعدل', 'Rate')}</th><th>{tr_('العمولة', 'Commission')}</th></tr></thead><tbody>"
        + sheet_rows +
        f"<tr class='tt'><td class='tx' colspan='4'>{tr_('إجمالي العمولة الأساسية', 'Total primary')}</td><td class='n'>{cm_money(prim_total)}</td></tr></tbody></table>"
        f"<div class='sec'>2) {tr_('الحافز الإضافي — PCMO سنثتيك', 'Additional incentive — PCMO synthetic')}</div>"
        f"<div class='ln'><span>{tr_('إنجاز السنثتيك', 'Synthetic achievement')}</span><b>{'—' if pd.isna(syn_a) else f'{syn_a:.1f}%'}</b></div>"
        f"<div class='ln'><span>{tr_('قاعدة الحساب', 'Calculation base')}</span><b>{cm_money(add_base_val)}</b></div>"
        f"<div class='ln'><span>{tr_('نسبة الحافز', 'Uplift')}</span><b>+{add_pct if cond_ok else 0}%</b></div>"
        f"<div class='ln'><span>{tr_('الحافز الإضافي', 'Additional incentive')}</span><b>{cm_money(add_amount)}</b></div>"
        f"<div class='sec'>3) KPI Factor</div>"
        f"<div class='ln'><span>{tr_('تحقيق الهدف', 'Target achieving')} ({'—' if pd.isna(tot_ach) else f'{tot_ach:.1f}%'})</span><b>{s_target}%</b></div>"
        f"<div class='ln'><span>{tr_('متأخرات الآجل', 'Overdue')} ({od_amount:,.0f} SAR)</span><b>{s_od}%</b></div>"
        f"<div class='ln'><span>{tr_('العملاء النشطون', 'Active customers')} ({n_active})</span><b>{s_ac}%</b></div>"
        f"<div class='ln'><span><b>KPI Factor</b></span><b>{kpi}%</b></div>"
        f"<div class='foot'><span>{tr_('الأرقام بالريال السعودي (SAR) · مذكرة عمولة الريتيل 2026', 'Amounts in SAR · Retail commission memo 2026')}</span></div>"
        "</div><button id='dl'></button><button id='dl2' style='display:none'></button></div>"
        f"<script>{js_x}</script></body></html>"
    )
    with st.container(key="card_cmsheet"):
        components.html(sheet_html, height=1150, scrolling=False)

    # ---------- تنزيل ----------
    detail = pd.DataFrame([
        {"Category": en_n, "Pack": pack, "Cartons": cn, "Achievement %": a, "Rate (SAR/ctn)": rate, "Commission (SAR)": comm}
        for _, _, _, en_n, pack, _, cn, a, _, rate, comm in rows
    ])
    summary_df = pd.DataFrame([
        {"Item": "Month", "Value": f"{month_c} {year}"},
        {"Item": "Primary commission (SAR)", "Value": round(prim_total, 2)},
        {"Item": "Additional incentive % ", "Value": add_pct if cond_ok else 0},
        {"Item": "Additional incentive (SAR)", "Value": round(add_amount, 2)},
        {"Item": "Total commission (SAR)", "Value": round(grand, 2)},
        {"Item": "Total achievement %", "Value": None if pd.isna(tot_ach) else round(tot_ach, 1)},
        {"Item": "Overdue >30d (SAR)", "Value": round(od_amount, 2)},
        {"Item": "Active customers", "Value": n_active},
        {"Item": "KPI factor %", "Value": kpi},
    ])
    st.download_button(
        tr_("📥 تنزيل حساب العمولة (Excel)", "📥 Download commission calculation (Excel)"),
        data=excel_bytes({"Summary": summary_df, "Primary": detail}),
        file_name=f"Commission_{year}_{month_c}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True, key="cm_dl",
    )


if page_choice == "commission":
    commission_page()
    st.stop()



# =========================================================
# 17. EXECUTIVE KPIs
# =========================================================

target_total = total(filtered.Target)
actual_total = total(filtered.Actual)
achievement = actual_total / target_total * 100 if pd.notna(actual_total) and pd.notna(target_total) and target_total > 0 else np.nan
remaining = target_total - actual_total if pd.notna(actual_total) and pd.notna(target_total) else np.nan

month_summary = summary(filtered, ["Month_Num", "Month"]).sort_values("Month_Num")
best_month_rows = month_summary.dropna(subset=["Actual"])
best_month = best_month_rows.loc[best_month_rows.Actual.idxmax(), "Month"] if not best_month_rows.empty else t["na"]

product_summary = summary(filtered, ["Product"])
best_prod_rows = product_summary.dropna(subset=["Actual"])
best_product = best_prod_rows.loc[best_prod_rows.Actual.idxmax(), "Product"] if not best_prod_rows.empty else t["na"]

k = st.columns(6)
k[0].metric(t["target"], num(target_total))
k[1].metric(t["actual"], num(actual_total))
k[2].metric(t["achievement"], pct(achievement))
k[3].metric(t["remaining"], num(remaining))
k[4].metric(t["best_month"], MONTH_AR.get(best_month, best_month) if lang == "ar" else best_month)
k[5].metric(t["best_product"], best_product)


# =========================================================
# 18. MONTHLY PERFORMANCE
# =========================================================

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown(f'<div class="section-heading">📈 {t["monthly"]} {year}</div>', unsafe_allow_html=True)
st.plotly_chart(
    monthly_chart(month_summary, [m for m in month_summary.Month if m in HOLIDAY_MONTHS]),
    use_container_width=True,
    config={"displayModeBar": False, "staticPlot": True}
)
st.markdown(
    f'<div class="pct-legend">'
    f'<span style="--c:{C["green"]}">{"تحقق المستهدف ≥ 100%" if lang == "ar" else "Target met ≥ 100%"}</span>'
    f'<span style="--c:{C["amber"]}">{"قريب من المستهدف 80–99%" if lang == "ar" else "Near target 80–99%"}</span>'
    f'<span style="--c:{C["red"]}">{"أقل من المستهدف < 80%" if lang == "ar" else "Below target < 80%"}</span>'
    f'</div>',
    unsafe_allow_html=True
)
st.markdown("<hr>", unsafe_allow_html=True)



# =========================================================
# 18b. PRICE LIST (شيت Total price) — عرض سعر تفاعلي
# =========================================================

PL_CAT_COLORS = {
    "mineral": "#16A34A", "synthetic": "#0EA5E9", "diesel": "#15803D", "gear oil": "#F59E0B",
    "atf": "#0284C7", "hydraulic": "#D97706", "coolant": "#0E9F8E", "grease": "#CA8A04",
    "adblue": "#6366F1", "brakes": "#EA580C",
}


def _xlsb_records(data):
    """يمرّ على سجلات BIFF12 (xlsb): (المعرّف، الحمولة)."""
    i, n = 0, len(data)
    while i < n:
        b = data[i]; i += 1
        rid = b & 0x7F
        if b & 0x80:
            b2 = data[i]; i += 1
            rid |= (b2 & 0x7F) << 7
        size, shift = 0, 0
        for _ in range(4):
            b = data[i]; i += 1
            size |= (b & 0x7F) << shift
            shift += 7
            if not b & 0x80:
                break
        yield rid, data[i:i + size]
        i += size


def _xlsb_hidden_rows(z, sheet_name):
    """الصفوف المخفية في ملف xlsb (علم fDyZero في BrtRowHdr)."""
    import struct
    from xml.etree import ElementTree as ET
    rid = None
    for r_id, p in _xlsb_records(z.read("xl/workbook.bin")):
        if r_id == 156:  # BrtBundleSh
            o = 8
            n1 = struct.unpack_from("<I", p, o)[0]; o += 4
            rel = p[o:o + 2 * n1].decode("utf-16le"); o += 2 * n1
            n2 = struct.unpack_from("<I", p, o)[0]; o += 4
            nm = p[o:o + 2 * n2].decode("utf-16le")
            if nm == sheet_name:
                rid = rel
    if rid is None:
        return frozenset()
    rels = ET.fromstring(z.read("xl/_rels/workbook.bin.rels"))
    target = next(r.attrib["Target"] for r in rels if r.attrib.get("Id") == rid)
    path = target.lstrip("/") if target.startswith("/") else "xl/" + target
    hid, total = set(), 0
    for r_id, p in _xlsb_records(z.read(path)):
        if r_id == 0 and len(p) >= 12:  # BrtRowHdr
            total += 1
            rw = struct.unpack_from("<I", p, 0)[0]
            if p[11] & 0x10:
                hid.add(rw + 1)
    if total and len(hid) > 0.6 * total:
        return frozenset()  # قراءة مشكوك بها
    return frozenset(hid)


@st.cache_data(show_spinner=False)
def hidden_rows_of_sheet(file_bytes, sheet_name):
    """أرقام الصفوف المخفية (أو المستبعدة بالفلتر) في شيت معيّن، بقراءة XML مباشرة."""
    import zipfile
    from xml.etree import ElementTree as ET
    try:
        z = zipfile.ZipFile(io.BytesIO(file_bytes))
        if "xl/workbook.bin" in z.namelist():
            return _xlsb_hidden_rows(z, sheet_name)
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rid = None
        for el in wb.iter():
            if el.tag.split("}")[-1] == "sheet" and el.attrib.get("name") == sheet_name:
                rid = next((v for k, v in el.attrib.items() if k.endswith("}id") or k == "id"), None)
        if rid is None:
            return frozenset()
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.attrib["Target"] for r in rels if r.attrib.get("Id") == rid)
        path = target.lstrip("/") if target.startswith("/") else "xl/" + target
        xml = z.read(path).decode("utf-8", "ignore")
        hid = set()
        for m in re.finditer(r"<(?:\w+:)?row\b[^>]*>", xml):
            tag = m.group(0)
            zero_h = re.search(r"""\bht\s*=\s*["']0(\.0+)?["']""", tag) and re.search(r"""customHeight\s*=\s*["'](1|true)["']""", tag)
            if re.search(r"""\bhidden\s*=\s*["'](1|true)["']""", tag) or zero_h:
                r = re.search(r"""\br\s*=\s*["'](\d+)["']""", tag)
                if r:
                    hid.add(int(r.group(1)))
        return frozenset(hid)
    except Exception:
        return frozenset()


@st.cache_data(show_spinner=False)
def read_sheet_cells(file_bytes, sheet_name):
    """قيم الشيت بأرقام الصفوف الحقيقية في Excel: {رقم الصف: [القيم]}. يعيد None إن تعذّرت القراءة."""
    try:
        import zipfile
        if "xl/workbook.bin" in zipfile.ZipFile(io.BytesIO(file_bytes)).namelist():
            from pyxlsb import open_workbook
            out = {}
            with open_workbook(io.BytesIO(file_bytes)) as xb:
                with xb.get_sheet(sheet_name) as sh:
                    for row in sh.rows(sparse=True):
                        vals = [None] * 14
                        rn = None
                        for c in row:
                            rn = c.r + 1
                            if c.c < 14:
                                vals[c.c] = c.v
                        if rn is not None:
                            out[rn] = vals
            return out
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
        ws = wb[sheet_name]
        out = {}
        for row in ws.iter_rows(min_row=1, max_col=14):
            rn = next((getattr(c, "row", None) for c in row if getattr(c, "row", None) is not None), None)
            if rn is None:
                continue
            out[int(rn)] = [getattr(c, "value", None) for c in row]
        wb.close()
        return out
    except Exception:
        return None



def price_sheet_diag(file_bytes, sheet_name):
    """تشخيص قراءة الصفوف المخفية: صيغة الملف، مسار الشيت، عدد الصفوف وعلاماتها."""
    import zipfile
    info = {}
    try:
        z = zipfile.ZipFile(io.BytesIO(file_bytes))
        names = z.namelist()
        info["format"] = "xlsb" if "xl/workbook.bin" in names else "xlsx"
        info["sheets_in_zip"] = [n for n in names if "worksheets/" in n and not n.endswith("/") and "_rels" not in n][:12]
        info["sheet_name"] = sheet_name
        if info["format"] == "xlsx":
            from xml.etree import ElementTree as ET
            wb = ET.fromstring(z.read("xl/workbook.xml"))
            rid = None
            for el in wb.iter():
                if el.tag.split("}")[-1] == "sheet" and el.attrib.get("name") == sheet_name:
                    rid = next((v for k, v in el.attrib.items() if k.endswith("}id") or k == "id"), None)
            rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            target = next((r.attrib["Target"] for r in rels if r.attrib.get("Id") == rid), None)
            info["target"] = target
            if target:
                path = target.lstrip("/") if target.startswith("/") else "xl/" + target
                xml = z.read(path).decode("utf-8", "ignore")
                tags = re.findall(r"<(?:\w+:)?row\b[^>]*>", xml)
                info["row_tags"] = len(tags)
                info["hidden_attr"] = sum(1 for tg in tags if re.search(r"hidden", tg))
                info["ht0"] = sum(1 for tg in tags if re.search(r"""\bht\s*=\s*["']0""", tg))
                info["autoFilter"] = bool(re.search(r"<(?:\w+:)?autoFilter", xml))
                info["sample_row_tag"] = tags[5] if len(tags) > 5 else (tags[0] if tags else "")
    except Exception as exc:
        info["error"] = f"{type(exc).__name__}: {exc}"
    return info


def price_sheet_name(sheets):
    name = next((n for n in sheets if "totalprice" in clean_column_name(n).replace(" ", "").replace("_", "")), None)
    if name is None:
        name = next((n for n in sheets if "price" in str(n).lower() or "عرض" in str(n)), None)
    return name


def price_list_from_sheet(sheets, hidden=frozenset(), cells=None):
    """يقرأ شيت Total price بأرقام صفوف Excel الحقيقية، ويستثني الصفوف المخفية/المفلترة."""
    name = price_sheet_name(sheets)
    if name is None:
        return None, None
    if cells:
        grid = [(rn, cells[rn]) for rn in sorted(cells)]
    else:  # احتياطي: pandas (قد تُحاذي الصفوف بشكل غير مثالي)
        df = sheets[name]
        raw = [list(df.columns)] + df.astype(object).values.tolist()
        grid = [(i + 1, row) for i, row in enumerate(raw)]
    hdr = next(
        (k for k, (_, row) in enumerate(grid) if any(str(v).strip().lower() == "description" for v in row if pd.notna(v))), None
    )
    if hdr is None:
        return None, name
    heads = {}
    for j, v in enumerate(grid[hdr][1]):
        if pd.notna(v):
            heads.setdefault(re.sub(r"\s+", " ", str(v).strip().lower()), j)

    def col(*names):
        return next((heads[n] for n in names if n in heads), None)

    idx = {
        "Disc": col("discount"), "Code": col("code"), "Desc": col("description"), "API": col("api"),
        "Price": col("price"), "Net": col("net price"), "VAT": col("after vat"),
    }
    if idx["Desc"] is None:
        return None, name
    rows, cat, skipped = [], "", 0
    for rn, row in grid[hdr + 1:]:
        a = row[0] if row else None
        if pd.notna(a) and str(a).strip():
            cat = str(a).strip()
        desc = row[idx["Desc"]] if idx["Desc"] < len(row) else None
        if pd.isna(desc) or not str(desc).strip():
            continue
        if rn in hidden:
            skipped += 1
            continue

        def val(k):
            j = idx[k]
            return row[j] if j is not None and j < len(row) else None

        def num_(k):
            v = pd.to_numeric(pd.Series([val(k)]), errors="coerce").iloc[0]
            return None if pd.isna(v) else float(v)

        code, api = val("Code"), val("API")
        rows.append({
            "Cat": cat or "—",
            "Disc": num_("Disc"),
            "Code": "" if pd.isna(code) else re.sub(r"\.0+$", "", str(code)),
            "Desc": re.sub(r"\s+", " ", str(desc).strip()),
            "API": "" if pd.isna(api) else str(api).strip(),
            "Price": num_("Price"), "Net": num_("Net"), "VAT": num_("VAT"),
        })
    pl = pd.DataFrame(rows) if rows else None
    if pl is not None:
        pl.attrs["skipped"] = skipped
    return pl, name


def price_list_html(pl, file_name):
    """عرض سعر احترافي: فئات، كمية قابلة للتعديل، إجمالي تلقائي، تنزيل كصورة (الأصناف المطلوبة فقط)."""
    esc = html.escape
    items = []
    for r in pl.itertuples():
        items.append({
            "cat": r.Cat, "code": r.Code, "desc": r.Desc, "api": r.API,
            "price": r.Price, "net": r.Net, "vat": r.VAT,
            "disc": None if r.Disc is None or pd.isna(r.Disc) or r.Disc <= 0 else round(float(r.Disc), 1),
        })
    cats = list(dict.fromkeys(pl["Cat"]))
    cfg = {
        "items": items, "cats": cats, "colors": {c: PL_CAT_COLORS.get(c.lower(), "#334E68") for c in cats},
        "seller": {
            "ar": COMPANY_AR, "en": COMPANY_EN, "vat": "300193268400003", "cr": "4030164751",
            "addr": "شارع الامير سلطان، مبنى 7051، السلامة، جدة، الرمز البريدي 23525، الرقم الإضافي 2661، SA",
        },
        "logo": "data:image/png;base64," + LOGO_B64,
        "T": {k: t[k] for k in ["pl_all", "pl_unhide", "th_code", "th_desc", "th_price", "th_net", "th_vat", "th_disc", "th_qty",
                                  "th_tot", "pl_before", "pl_vatl", "pl_after", "pl_customer", "pl_clear",
                                  "pl_items", "pl_count"]},
    }
    issued = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%d %H:%M")
    js = (
        PL_EXPORT_JS
        .replace("__LABEL2__", json.dumps(t["pl_dl2"]))
        .replace("__LABEL__", json.dumps("📸 تنزيل المستند الرسمي (فاتورة / عرض سعر) PNG" if lang == "ar" else "📸 Download official document (PNG)"))
        .replace("__BUSY__", json.dumps("⏳ ..."))
        .replace("__DONE__", json.dumps("✅ OK"))
        .replace("__FAIL__", json.dumps("⚠️"))
        .replace("__FILE__", json.dumps(file_name))
    )
    d = "rtl" if lang == "ar" else "ltr"
    css = """
#sheet { padding:16px 14px 12px; }
.bar2 { display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin:0 0 10px; }
.bar2 label { font-size:12px; font-weight:700; color:#52637A; }
#cust { flex:1; min-width:130px; border:1px solid #CBD5E1; border-radius:8px; padding:7px 9px; font:inherit; font-size:13px; color:#0B2545; }
#clr { all:unset; cursor:pointer; font-size:12px; font-weight:700; color:#B42318; border:1px solid #F2B8B5; border-radius:8px; padding:6px 10px; }
.chips { display:flex; gap:6px; flex-wrap:wrap; margin:0 0 10px; }
.chip { all:unset; cursor:pointer; font-size:13.5px; font-weight:700; padding:6px 14px; border-radius:999px; border:1.5px solid var(--c); color:var(--c); background:#fff; }
.chip.on { background:var(--c); color:#fff; }
table.pl { table-layout:auto; }
table.pl th { font-size:12.5px; padding:10px 6px; white-space:nowrap; }
table.pl td { padding:8px 6px; font-size:14px; border-bottom:1px solid #EDF2F7; background:transparent !important; }
table.pl td.ds { text-align:start; white-space:normal; direction:ltr; font-weight:700; color:#0B2545; min-width:190px; line-height:1.4; font-size:14px; }
table.pl td.ds small { display:none; color:#7A8AA0; font-weight:600; }
table.pl td.cd { color:#52637A; direction:ltr; }
.hx { all:unset; cursor:pointer; float:inline-end; font-size:11px; color:#94A3B8; border:1px solid #E2E8F0; border-radius:50%; width:20px; height:20px; text-align:center; line-height:19px; margin-inline-start:6px; }
.hx:hover { color:#B42318; border-color:#F2B8B5; }
#unhide { all:unset; cursor:pointer; font-size:12.5px; font-weight:700; padding:5px 12px; border-radius:999px; border:1.5px dashed #B42318; color:#B42318; }
table.pl td.dc { color:#B42318; font-weight:700; }
table.pl td.vt { font-weight:800; color:#0B2545; }
table.pl td.tt { font-weight:800; color:#0B2545; min-width:62px; }
table.pl tbody tr:not(.cat):hover td { background:#F6F9FC !important; }
table.pl tr.cat td { background:var(--c) !important; color:#fff; font-weight:800; text-align:start; font-size:14px; padding:7px 12px; border:0; letter-spacing:.4px; }
table.pl tr.cat td span { font-weight:600; opacity:.85; font-size:11px; margin-inline-start:8px; }
.qi { width:68px; text-align:center; border:1.5px solid #94A3B8; border-radius:8px; padding:8px 2px; font:inherit; font-size:15px; font-weight:700; color:#0B2545; background:#FFFBEB; }
.qi:focus { outline:none; border-color:#0E9F8E; background:#fff; }
.qv { display:none; font-weight:800; }
.hasq td { background:#ECFDF5 !important; }
.exporting #cu, .exporting #off, .exporting #seg, .exporting .qi, .exporting .bar2 label, .exporting #clr, .exporting .chips { display:none !important; }
.exporting .qv { display:inline; }
.exporting #cust { outline:none; border:0; padding:0; font-weight:800; font-size:14px; background:transparent; }
.exporting .bar2.empty { display:none; }
.exporting.only tr.nq, .exporting.only tr.cat.nq { display:none; }
.sum { margin-top:12px; border-radius:12px; overflow:hidden; border:1px solid #0B2545; }
.sum .rw { display:flex; justify-content:space-between; padding:10px 16px; font-size:15px; background:#F1F5F9; color:#334E68; font-weight:700; border-bottom:1px solid #E2E8F0; }
.sum .rw b { direction:ltr; font-variant-numeric:tabular-nums; color:#0B2545; }
.sum .rw.gt { background:#0B2545; color:#fff; font-size:18px; font-weight:800; border:0; }
.sum .rw.gt b { color:#fff; }
#dl2 { width:100%; height:44px; margin-top:8px; border:0; border-radius:11px; cursor:pointer; background:linear-gradient(100deg,#0B2545,#13315C); color:#fff; font-family:inherit; font-size:15px; font-weight:700; }
#dl2:disabled { opacity:.7; cursor:wait; }
.sumline { text-align:center; font-size:11.5px; color:#52637A; margin-top:6px; }
.seg { display:flex; gap:8px; margin:0 0 10px; }
.seg button { all:unset; cursor:pointer; flex:1; text-align:center; padding:9px 6px; border-radius:10px; border:1.5px solid #0B2545; color:#0B2545; font-weight:800; font-size:14px; }
.seg button.on { background:#0B2545; color:#fff; }
#off { margin:0 0 10px; border:1px solid #D9E2EC; border-radius:10px; padding:6px 10px; background:#F8FAFC; }
#off summary { cursor:pointer; font-weight:800; font-size:13.5px; color:#0B2545; padding:4px 0; }
#offg { display:grid; grid-template-columns:1fr 1fr; gap:8px 10px; margin-top:8px; }
#offg label { display:block; font-size:11.5px; font-weight:700; color:#52637A; margin-bottom:2px; }
#offg input, #offg select { width:100%; box-sizing:border-box; border:1px solid #CBD5E1; border-radius:8px; padding:7px 8px; font:inherit; font-size:13px; color:#0B2545; background:#fff; }
#offg .w { grid-column:1 / -1; }
#offg h4 { grid-column:1 / -1; margin:6px 0 0; font-size:12.5px; color:#0B2545; border-bottom:1px solid #D9E2EC; padding-bottom:3px; }
#docprev { margin-top:14px; border-top:2px dashed #CBD5E1; padding-top:10px; }
#docprev .cap { font-weight:800; font-size:13px; color:#0B2545; margin-bottom:6px; }
#docbox { direction:ltr; width:100%; overflow:hidden; border:1px solid #D9E2EC; border-radius:8px; background:#fff; }
#docin { transform-origin:top left; width:760px; }
.od { width:760px; box-sizing:border-box; background:#fff; color:#111; padding:26px 30px 24px; font-size:12px; direction:ltr; }
.od .top { display:flex; justify-content:space-between; align-items:flex-start; }
.od .top img { height:58px; }
.od .ttl { display:flex; justify-content:flex-start; gap:16px; align-items:baseline; margin-top:6px; }
.od .qr { width:104px; height:104px; } .od .qr svg { width:104px; height:104px; display:block; }
.od .mt { align-items:flex-start; }
#cu { margin:0 0 10px; border:1px solid #D9E2EC; border-radius:10px; padding:6px 10px; background:#F8FAFC; }
#cu summary { cursor:pointer; font-weight:800; font-size:13.5px; color:#0B2545; padding:4px 0; }
#cug { display:grid; grid-template-columns:1fr 1fr; gap:8px 10px; margin-top:8px; }
#cug label { display:block; font-size:11.5px; font-weight:700; color:#52637A; margin-bottom:2px; }
#cug input { width:100%; box-sizing:border-box; border:1px solid #CBD5E1; border-radius:8px; padding:7px 8px; font:inherit; font-size:13px; color:#0B2545; background:#fff; }
#cug .w { grid-column:1 / -1; }
#cuadd { all:unset; cursor:pointer; grid-column:1 / -1; text-align:center; padding:9px; border-radius:10px; background:#0E9F8E; color:#fff; font-weight:800; font-size:14px; }
#culist { margin-top:8px; font-size:12.5px; }
#culist .r { display:flex; align-items:center; justify-content:space-between; gap:6px; padding:5px 0; border-bottom:1px solid #E2E8F0; }
#culist .r button { all:unset; cursor:pointer; color:#B42318; font-weight:800; padding:2px 8px; border:1px solid #F2B8B5; border-radius:8px; }
.od .ttl b { font-size:22px; } .od .ttl b.ar { direction:rtl; }
.od .mt { display:flex; justify-content:space-between; gap:12px; margin-top:6px; font-size:12px; }
.od .mt div { flex:1; } .od .mt span { color:#555; } .od .mt b { margin-inline-start:4px; }
.od th { background:#fff !important; color:#111 !important; font-size:11px; }
.od td { text-align:left; background:#fff !important; }
.od .mt b { direction:ltr; unicode-bidi:isolate; }
.od .rule { border-top:2px solid #D40511; margin:10px 0 14px; }
.od .parties { display:flex; gap:12px; }
.od .box { flex:1; border:1px solid #CBD2DA; border-radius:8px; padding:8px 10px; line-height:1.55; }
.od .box h5 { margin:0 0 4px; font-size:12px; display:flex; justify-content:space-between; }
.od .box .n1 { font-weight:800; font-size:13.5px; direction:rtl; text-align:right; }
.od .box .n2 { font-size:11.5px; color:#333; }
.od .kv { display:flex; justify-content:space-between; gap:6px; font-size:12px; }
.od .kv b { direction:ltr; }
.od .ad { font-size:11.5px; color:#333; direction:rtl; text-align:right; margin-top:3px; }
.od table { width:100%; border-collapse:collapse; margin-top:14px; font-size:11.5px; }
.od th { border:1px solid #CBD2DA; padding:5px 4px; font-weight:600; text-align:left; vertical-align:top; line-height:1.35; }
.od td { border:1px solid #CBD2DA; padding:6px 4px; vertical-align:top; }
.od td.nn { text-align:right; white-space:nowrap; } .od td.it { line-height:1.45; }
.od td.it small { color:#555; font-size:10.5px; display:block; }
.od .tots { margin:14px 0 0 auto; width:62%; border:1px solid #CBD2DA; border-collapse:collapse; }
.od .tots div { display:flex; justify-content:space-between; padding:6px 10px; border-bottom:1px solid #CBD2DA; font-size:12px; }
.od .tots div.g { font-weight:800; font-size:14px; border-bottom:0; }
.od .nt { margin-top:12px; font-size:11.5px; color:#333; direction:rtl; text-align:right; }
.od .ft { text-align:center; margin-top:16px; font-size:11.5px; color:#333; }
@container (max-width: 560px) {
  table.pl .c-code, table.pl .c-api, table.pl .c-price, table.pl .c-disc { display:none; }
  table.pl td.ds small { display:block; }
  table.pl th, table.pl td { font-size:11px; padding:6px 3px; }
  .qi { width:46px; }
  table.pl td.ds { min-width:0; }
  table.pl th:last-child, table.pl td:last-child { display:table-cell; }
}
"""
    js_app = """
(function(){
  var CFG = __CFG__, T = CFG.T, qty = {}, curCat = null, KEY = "plq_v1";
  try { qty = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
  var hid = {}, HK = "plhide_v1";
  try { hid = JSON.parse(localStorage.getItem(HK) || "{}"); } catch (e) {}
  var body = document.getElementById("tb"), sheet = document.getElementById("sheet"), cust = document.getElementById("cust");
  function f2(x){ return x.toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2}); }
  function esc(s){ var e=document.createElement("div"); e.textContent=s; return e.innerHTML; }
  var h = "", lastCat = null;
  CFG.items.forEach(function(it, i){
    if (it.cat !== lastCat) {
      h += '<tr class="cat" data-cat="'+esc(it.cat)+'"><td colspan="9" style="--c:'+CFG.colors[it.cat]+'">'+esc(it.cat)+'<span class="cc"></span></td></tr>';
      lastCat = it.cat;
    }
    h += '<tr class="it nq" data-i="'+i+'" data-cat="'+esc(it.cat)+'">'
      + '<td class="c-code cd">'+esc(it.code)+'</td>'
      + '<td class="ds">'+esc(it.desc)+'<button class="hx" data-i="'+i+'" title="hide">✕</button><small>'+esc(it.code)+(it.api?' · '+esc(it.api):'')+(it.disc==null?'':' · -'+it.disc.toFixed(1)+'%')+'</small></td>'
      + '<td class="c-api">'+esc(it.api)+'</td>'
      + '<td class="n c-price">'+(it.price==null?'':f2(it.price))+'</td>'
      + '<td class="c-disc dc">'+(it.disc==null?'':it.disc.toFixed(1)+'%')+'</td>'
      + '<td class="n">'+(it.net==null?'':f2(it.net))+'</td>'
      + '<td class="n vt">'+(it.vat==null?'':f2(it.vat))+'</td>'
      + '<td><input class="qi" type="number" inputmode="numeric" min="0" step="1" data-i="'+i+'"><span class="qv"></span></td>'
      + '<td class="n tt"></td></tr>';
  });
  body.innerHTML = h;
  var chips = document.getElementById("chips"), ch = '<button class="chip on" style="--c:#0B2545" data-c="">'+esc(T.pl_all)+'</button>';
  CFG.cats.forEach(function(c){ ch += '<button class="chip" style="--c:'+CFG.colors[c]+'" data-c="'+esc(c)+'">'+esc(c)+'</button>'; });
  ch += '<button id="unhide" style="display:none"></button>';
  chips.innerHTML = ch;

  var customs = [], CUK = "plcustom_v1";
  try { customs = JSON.parse(localStorage.getItem(CUK) || "[]"); } catch (e) {}
  function recalc(){
    var q = 0, before = 0, n = 0, catQ = {};
    body.querySelectorAll("tr.it").forEach(function(tr){
      var i = +tr.dataset.i, it = CFG.items[i], v = +qty[i] || 0, inp = tr.querySelector(".qi");
      if (document.activeElement !== inp) inp.value = v ? v : "";
      tr.querySelector(".qv").textContent = v ? v : "";
      var tot = v * (it.net || 0);
      tr.querySelector(".tt").textContent = v ? f2(tot) : "";
      tr.classList.toggle("hasq", v > 0); tr.classList.toggle("nq", !(v > 0));
      if (v > 0) { q += v; before += tot; n++; catQ[it.cat] = (catQ[it.cat]||0) + v; }
    });
    body.querySelectorAll("tr.cat").forEach(function(tr){
      var c = tr.dataset.cat; tr.querySelector(".cc").textContent = catQ[c] ? ("· "+catQ[c]) : "";
      tr.classList.toggle("nq", !catQ[c]);
    });
    customs.forEach(function(c){ var tx = Math.max(0, c.q*c.p - (c.d||0)); before += tx; q += c.q; n++; });
    var vat = before * 0.15;
    document.getElementById("s_before").textContent = f2(before);
    document.getElementById("s_vat").textContent = f2(vat);
    document.getElementById("s_after").textContent = f2(before + vat);
    document.getElementById("s_line").textContent = n ? (T.pl_count.replace("{n}", n).replace("{q}", q)) : "";
    try { localStorage.setItem(KEY, JSON.stringify(qty)); } catch (e) {}
    document.querySelector(".bar2").classList.toggle("empty", !cust.value && true);
    return n;
  }
  function key(i){ return CFG.items[i].code || ("#"+i); }
  function applyFilter(){
    var vis = {}, nh = 0;
    body.querySelectorAll("tr.it").forEach(function(tr){
      var i = +tr.dataset.i, h = !!hid[key(i)];
      if (h) nh++;
      tr.classList.toggle("mh", h);
      var show = !h && (!curCat || tr.dataset.cat === curCat);
      tr.style.display = show ? "" : "none";
      if (show) vis[tr.dataset.cat] = 1;
    });
    body.querySelectorAll("tr.cat").forEach(function(tr){ tr.style.display = vis[tr.dataset.cat] ? "" : "none"; });
    var u = document.getElementById("unhide");
    u.style.display = nh ? "" : "none"; u.textContent = T.pl_unhide.replace("{n}", nh);
  }
  body.addEventListener("click", function(e){
    var b = e.target.closest(".hx"); if (!b) return;
    var i = +b.dataset.i; hid[key(i)] = 1; delete qty[i];
    try { localStorage.setItem(HK, JSON.stringify(hid)); } catch (er) {}
    recalc(); applyFilter();
  });
  document.addEventListener("click", function(e){
    if (e.target.id !== "unhide") return;
    hid = {}; try { localStorage.setItem(HK, "{}"); } catch (er) {}
    applyFilter(); recalc();
  });
  body.addEventListener("input", function(e){
    var el = e.target; if (!el.classList.contains("qi")) return;
    var v = parseFloat(el.value); qty[el.dataset.i] = (isFinite(v) && v > 0) ? v : 0; recalc();
  });
  chips.addEventListener("click", function(e){
    var b = e.target.closest(".chip"); if (!b || b.id === "unhide") return;
    curCat = b.dataset.c || null;
    chips.querySelectorAll(".chip").forEach(function(x){ x.classList.toggle("on", x === b); });
    applyFilter();
  });
  document.getElementById("clr").addEventListener("click", function(){ qty = {}; recalc(); });
  cust.addEventListener("input", function(){ document.querySelector(".bar2").classList.toggle("empty", !cust.value); });
  // ======== المستند الرسمي (فاتورة ضريبية / عرض سعر) ========
  var OK = "plofficial_v1", CK = "plcust_v1", mode = "inv", off = {}, cmap = {};
  try { off = JSON.parse(localStorage.getItem(OK) || "{}"); } catch (e) {}
  try { cmap = JSON.parse(localStorage.getItem(CK) || "{}"); } catch (e) {}
  var S = CFG.seller;
  var FIELDS = [
    ["h","بيانات البائع"],
    ["s_ar","اسم البائع (عربي)",S.ar],["s_en","Seller name (EN)",S.en],["s_vat","الرقم الضريبي للبائع",S.vat],["s_cr","السجل التجاري",S.cr],["s_addr","عنوان البائع",S.addr,1],
    ["h","بيانات المشتري (تُحفظ لكل عميل)"],
    ["b_en","Buyer name (EN)",""],["b_vat","الرقم الضريبي للمشتري",""],["b_id","الهوية / السجل",""],["b_addr","عنوان المشتري",""],
    ["h","بيانات المستند"],
    ["d_no","رقم المستند (اتركه فارغاً للترقيم التلقائي)",""],["d_dt","التاريخ والوقت",""],["d_sm","المندوب",""],
    ["d_pay","نوع الدفع","cash","sel"],["d_note","ملاحظة تظهر أسفل المستند",""]
  ];
  var BUYER = {b_en:1,b_vat:1,b_id:1,b_addr:1};
  function pad(n){ return (n<10?"0":"")+n; }
  function nowStr(){ var d=new Date(); return d.getFullYear()+"-"+pad(d.getMonth()+1)+"-"+pad(d.getDate())+" "+pad(d.getHours())+":"+pad(d.getMinutes())+":"+pad(d.getSeconds()); }
  function val(k, dv){ return (off[k]!=null && off[k]!=="") ? off[k] : (dv||""); }
  var og = document.getElementById("offg"), oh = "";
  FIELDS.forEach(function(F){
    if (F[0]==="h"){ oh += '<h4>'+esc(F[1])+'</h4>'; return; }
    if (F[3]==="sel"){ oh += '<div><label>'+esc(F[1])+'</label><select data-k="'+F[0]+'"><option value="cash">نقدي Cash</option><option value="credit">آجل Credit</option></select></div>'; return; }
    oh += '<div'+(F[3]?' class="w"':'')+'><label>'+esc(F[1])+'</label><input type="text" data-k="'+F[0]+'" placeholder="'+esc(F[2]||"")+'"></div>';
  });
  og.innerHTML = oh;
  function fillInputs(){
    og.querySelectorAll("[data-k]").forEach(function(el){
      var k = el.dataset.k, F = FIELDS.filter(function(x){return x[0]===k;})[0];
      el.value = (off[k]!=null) ? off[k] : (F && F[2] && !BUYER[k] && k!=="d_pay" ? F[2] : (k==="d_pay" ? (off[k]||"cash") : ""));
    });
  }
  fillInputs();
  function saveOff(){ try { localStorage.setItem(OK, JSON.stringify(off)); } catch (e) {} }
  function saveBuyer(){
    var n = (cust.value||"").trim(); if (!n) return;
    cmap[n] = {b_en:off.b_en||"", b_vat:off.b_vat||"", b_id:off.b_id||"", b_addr:off.b_addr||""};
    try { localStorage.setItem(CK, JSON.stringify(cmap)); } catch (e) {}
  }
  og.addEventListener("input", function(e){
    var el = e.target, k = el.dataset.k; if (!k) return;
    off[k] = el.value; saveOff(); if (BUYER[k]) saveBuyer(); drawDoc();
  });
  cust.addEventListener("input", function(){
    var n = (cust.value||"").trim(), c = cmap[n];
    if (c) { for (var k in c) { off[k] = c[k]; } saveOff(); fillInputs(); }
    drawDoc();
  });
  document.getElementById("seg").addEventListener("click", function(e){
    var b = e.target.closest("button"); if (!b) return; mode = b.dataset.m;
    this.querySelectorAll("button").forEach(function(x){ x.classList.toggle("on", x===b); });
    drawDoc();
  });
  function docNo(){
    var v = (off.d_no||"").trim(); if (v) return v;
    var d = new Date(); return (mode==="inv" ? "INV-" : "QT-") + d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate())+"-"+pad(d.getHours())+pad(d.getMinutes());
  }
  function lines(){
    var L = [];
    CFG.items.forEach(function(it, i){
      var v = +qty[i] || 0; if (!(v > 0) || hid[key(i)]) return;
      var price = (it.price != null ? it.price : (it.net || 0)), net = (it.net != null ? it.net : price);
      var gross = v * price, taxable = v * net, disc = gross - taxable, vat = taxable * 0.15;
      L.push({it: it, q: v, price: price, disc: disc, taxable: taxable, vat: vat, tot: taxable + vat, gross: gross, unit: "Crtn"});
    });
    customs.forEach(function(c){
      var gross = c.q * c.p, disc = Math.min(c.d || 0, gross), taxable = gross - disc, vat = taxable * 0.15;
      L.push({it: {desc: c.n, code: c.e || "", api: ""}, q: c.q, price: c.p, disc: disc, taxable: taxable, vat: vat, tot: taxable + vat, gross: gross, unit: c.u || "Crtn"});
    });
    return L;
  }
  // ======== QR ضريبي (ZATCA TLV) ========
  function tlv(t, str){ var b = new TextEncoder().encode(String(str)); var o = new Uint8Array(b.length + 2); o[0] = t; o[1] = b.length; o.set(b, 2); return o; }
  function zatca(dt, tot, vat){
    var iso = (dt || "").replace(" ", "T"); if (iso.length === 16) iso += ":00"; if (iso && iso.slice(-1) !== "Z") iso += "Z";
    var parts = [tlv(1, val("s_ar", S.ar)), tlv(2, val("s_vat", S.vat)), tlv(3, iso), tlv(4, tot.toFixed(2)), tlv(5, vat.toFixed(2))];
    var n = 0; parts.forEach(function(x){ n += x.length; });
    var all = new Uint8Array(n), k = 0; parts.forEach(function(x){ all.set(x, k); k += x.length; });
    var bin = ""; for (var i = 0; i < all.length; i++) bin += String.fromCharCode(all[i]);
    return btoa(bin);
  }
  function qrSvg(on, dt, tot, vat){
    if (!on || typeof qrcode !== "function") return "";
    try { var q = qrcode(0, "M"); q.addData(zatca(dt, tot, vat)); q.make(); return q.createSvgTag(2, 0); } catch (e) { return ""; }
  }
  (function(){
    if (typeof qrcode === "function") return;
    var sc = document.createElement("script");
    sc.src = "https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js";
    sc.onload = function(){ try { drawDoc(); } catch (e) {} };
    document.head.appendChild(sc);
  })();
  // ======== أصناف إضافية ========
  function drawCustoms(){
    var l = document.getElementById("culist"), h = "";
    customs.forEach(function(c, i){
      h += '<div class="r"><span>'+esc(c.n)+' · '+c.q+' × '+f2(c.p)+(c.d ? ' − '+f2(c.d) : '')+'</span><button data-ci="'+i+'">✕</button></div>';
    });
    l.innerHTML = h;
  }
  function saveCustoms(){ try { localStorage.setItem(CUK, JSON.stringify(customs)); } catch (e) {} }
  document.getElementById("cuadd").addEventListener("click", function(){
    var n = document.getElementById("cu_n").value.trim(), q = parseFloat(document.getElementById("cu_q").value),
        p = parseFloat(document.getElementById("cu_p").value), d = parseFloat(document.getElementById("cu_d").value) || 0;
    if (!n || !(q > 0) || !(p >= 0)) return;
    customs.push({n: n, e: document.getElementById("cu_e").value.trim(), u: document.getElementById("cu_u").value.trim() || "Crtn", q: q, p: p, d: d});
    saveCustoms(); drawCustoms(); recalc();
    ["cu_n","cu_e","cu_p"].forEach(function(id){ document.getElementById(id).value = ""; });
  });
  document.getElementById("culist").addEventListener("click", function(e){
    var b = e.target.closest("button"); if (!b) return;
    customs.splice(+b.dataset.ci, 1); saveCustoms(); drawCustoms(); recalc();
  });
  drawCustoms();
  window.__plDocName = function(){ return (mode==="inv" ? "TaxInvoice_" : "Quotation_") + docNo().replace(/[^\\w\\-]+/g,"_") + ".png"; };
  window.__plDocNode = function(){
    var L = lines(), sg = 0, sd = 0, st_ = 0, sv = 0, stt = 0, rows = "";
    L.forEach(function(r, i){
      sg += r.gross; sd += r.disc; st_ += r.taxable; sv += r.vat; stt += r.tot;
      rows += '<tr><td>'+(i+1)+'</td><td class="it" dir="auto">'+esc(r.it.desc)+'<small>'+esc(r.it.code||"")+(r.it.api?" · "+esc(r.it.api):"")+'</small></td><td>'+esc(r.unit||"Crtn")+'</td>'
        + '<td class="nn">'+r.q+'</td><td class="nn">'+f2(r.price)+'</td><td class="nn">'+f2(r.disc)+'</td><td class="nn">'+f2(r.taxable)+'</td><td class="nn">15%</td><td class="nn">'+f2(r.vat)+'</td><td class="nn">'+f2(r.tot)+'</td></tr>';
    });
    if (!rows) rows = '<tr><td colspan="10" style="text-align:center;color:#777;padding:14px">—</td></tr>';
    var dt = (off.d_dt||"").trim() || nowStr();
    var pay = (off.d_pay==="credit");
    var titleEn = mode==="inv" ? ("Tax Invoice – " + (pay?"Credit":"Cash")) : "Price Quotation";
    var titleAr = mode==="inv" ? ("فاتورة ضريبية – " + (pay?"آجل":"نقدي")) : "عرض سعر";
    var noLbl = mode==="inv" ? 'Invoice No / رقم الفاتورة' : 'Quotation No / رقم العرض';
    var dtLbl = mode==="inv" ? 'Issue date & time / تاريخ ووقت الإصدار' : 'Date / التاريخ';
    var buyerAr = (cust.value||"").trim();
    var d = document.createElement("div"); d.className = "od";
    d.innerHTML =
      '<div class="top"><img src="'+CFG.logo+'"><div class="qr">'+qrSvg(mode==="inv", dt, stt, sv)+'</div></div>'
      + '<div class="ttl"><b>'+esc(titleEn)+'</b><b class="ar">'+esc(titleAr)+'</b></div>'
      + '<div class="mt"><div><span>'+noLbl+'</span><b>'+esc(docNo())+'</b></div><div><span>'+dtLbl+'</span><b>'+esc(dt)+'</b></div></div>'
      + ((off.d_sm||"").trim() ? '<div class="mt"><div><span>Salesman / المندوب</span><b>'+esc(off.d_sm)+'</b></div></div>' : '')
      + '<div class="rule"></div>'
      + '<div class="parties">'
      +   '<div class="box"><h5><span>SELLER /</span><span>البائع</span></h5><div class="n1">'+esc(val("s_ar",S.ar))+'</div><div class="n2">'+esc(val("s_en",S.en))+'</div>'
      +     '<div class="kv"><span>VAT No / الرقم الضريبي</span><b>'+esc(val("s_vat",S.vat))+'</b></div><div class="kv"><span>CR No / السجل التجاري</span><b>'+esc(val("s_cr",S.cr))+'</b></div><div class="ad">'+esc(val("s_addr",S.addr))+'</div></div>'
      +   '<div class="box"><h5><span>BUYER /</span><span>المشتري</span></h5><div class="n1">'+esc(buyerAr||"—")+'</div><div class="n2">'+esc(off.b_en||"")+'</div>'
      +     ((off.b_vat||"").trim() ? '<div class="kv"><span>VAT No / الرقم الضريبي</span><b>'+esc(off.b_vat)+'</b></div>' : '')
      +     ((off.b_id||"").trim() ? '<div class="kv"><span>ID / الهوية</span><b>'+esc(off.b_id)+'</b></div>' : '')
      +     '<div class="ad">'+esc(off.b_addr||"")+'</div></div>'
      + '</div>'
      + '<table><thead><tr><th style="width:22px">#</th><th>Item<br>الصنف</th><th>Unit<br>الوحدة</th><th>Qty<br>الكمية</th><th>Unit price<br>سعر الوحدة</th><th>Discount<br>الخصم</th><th>Taxable amount<br>المبلغ الخاضع للضريبة</th><th>VAT rate<br>نسبة الضريبة</th><th>VAT<br>مبلغ الضريبة</th><th>Total incl. VAT<br>الإجمالي شامل الضريبة</th></tr></thead><tbody>'+rows+'</tbody></table>'
      + '<div class="tots">'
      +   '<div><span>Total before discount / الإجمالي قبل الخصم</span><b>'+f2(sg)+'</b></div>'
      +   '<div><span>Discount / الخصم</span><b>'+f2(sd)+'</b></div>'
      +   '<div><span>Total excluding VAT / الإجمالي غير شامل الضريبة</span><b>'+f2(st_)+'</b></div>'
      +   '<div><span>VAT total / مجموع ضريبة القيمة المضافة</span><b>'+f2(sv)+'</b></div>'
      +   '<div class="g"><span>Total including VAT / الإجمالي شامل الضريبة</span><b>'+f2(stt)+' SAR</b></div>'
      + '</div>'
      + ((off.d_note||"").trim() ? '<div class="nt">'+esc(off.d_note)+'</div>' : '')
      + '<div class="ft">All amounts in Saudi Riyal (SAR) · جميع المبالغ بالريال السعودي</div>';
    return d;
  };
  function drawDoc(){
    var box = document.getElementById("docbox"), inn = document.getElementById("docin");
    inn.innerHTML = ""; var n = window.__plDocNode(); inn.appendChild(n);
    var sc = Math.min(1, box.clientWidth / 760 || 1);
    inn.style.transform = "scale(" + sc + ")";
    box.style.height = Math.ceil(n.offsetHeight * sc + 2) + "px";
  }
  window.addEventListener("resize", drawDoc);
  var _rc = recalc; recalc = function(){ var r = _rc.apply(null, arguments); try { drawDoc(); } catch (e) {} return r; };
  window.__plRecalc = recalc; window.__plHidden = function(i){ return !!hid[key(i)]; };
  applyFilter();
  recalc(); document.querySelector(".bar2").classList.toggle("empty", !cust.value);
})();
""".replace("__CFG__", json.dumps(cfg, ensure_ascii=False))
    return (
        f"<!doctype html><html dir='{d}' lang='{lang}'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<style>{STATEMENT_CSS}{css}</style></head><body><div id='wrap'><div id='sheet'>"
        "<div class='lh'>"
        f"<div class='ar'>{esc(COMPANY_AR)}</div>"
        f"<img alt='logo' src='data:image/png;base64,{LOGO_B64}'>"
        f"<div class='en'>{esc(COMPANY_EN)}</div></div>"
        f"<div class='title'><b>{t['price_list']} · Total Energies</b><span>{issued}</span></div>"
        f"<div class='bar2'><label for='cust'>{t['pl_customer']}</label><input id='cust' type='text'>"
        f"<button id='clr'>{t['pl_clear']}</button></div>"
        "<div class='seg' id='seg'><button data-m='inv' class='on'>🧾 فاتورة ضريبية</button><button data-m='q'>📄 عرض سعر</button></div>"
        "<details id='off'><summary>⚙️ البيانات الرسمية (الرقم الضريبي وبيانات العميل — قابلة للتعديل)</summary><div id='offg'></div></details>"
        "<details id='cu'><summary>➕ إضافة صنف آخر (غير موجود في القائمة)</summary><div id='cug'>"
        "<div class='w'><label>اسم الصنف</label><input id='cu_n' type='text'></div>"
        "<div class='w'><label>الوصف بالإنجليزي / الكود (اختياري)</label><input id='cu_e' type='text'></div>"
        "<div><label>الوحدة</label><input id='cu_u' type='text' value='Crtn'></div>"
        "<div><label>الكمية</label><input id='cu_q' type='number' inputmode='decimal' min='0' step='any' value='1'></div>"
        "<div><label>سعر الوحدة (قبل الضريبة)</label><input id='cu_p' type='number' inputmode='decimal' min='0' step='any'></div>"
        "<div><label>الخصم (مبلغ للسطر)</label><input id='cu_d' type='number' inputmode='decimal' min='0' step='any' value='0'></div>"
        "<button id='cuadd'>➕ إضافة للمستند</button></div><div id='culist'></div></details>"
        "<div class='chips' id='chips'></div>"
        "<table class='pl'><thead><tr>"
        f"<th class='c-code'>{t['th_code']}</th><th>{t['th_desc']}</th><th class='c-api'>API</th>"
        f"<th class='c-price'>{t['th_price']}</th><th class='c-disc'>{t['th_disc']}</th><th>{t['th_net']}</th><th>{t['th_vat']}</th>"
        f"<th>{t['th_qty']}</th><th>{t['th_tot']}</th>"
        "</tr></thead><tbody id='tb'></tbody></table>"
        "<div class='sum'>"
        f"<div class='rw'><span>{t['pl_before']}</span><b id='s_before'>0.00</b></div>"
        f"<div class='rw'><span>{t['pl_vatl']}</span><b id='s_vat'>0.00</b></div>"
        f"<div class='rw gt'><span>{t['pl_after']}</span><b id='s_after'>0.00</b></div></div>"
        "<div class='sumline' id='s_line'></div>"
        "<div id='docprev'><div class='cap'>👁️ معاينة المستند الرسمي</div><div id='docbox'><div id='docin'></div></div></div>"
        f"<div class='foot'><span>{t['pl_note']}</span></div></div>"
        "<button id='dl'></button><button id='dl2'></button></div>"
        f"<script>{js}</script><script>{js_app}</script></body></html>"
    )


def render_price_list():
    with st.container(key="card_pricelist"):
        st.markdown(f'<div class="panel-heading">🏷️ {t["price_list"]}</div>', unsafe_allow_html=True)
        name = price_sheet_name(sheets)
        fb = uploaded.getvalue()
        hidden = hidden_rows_of_sheet(fb, name) if name else frozenset()
        cells = read_sheet_cells(fb, name) if name else None
        pl, _ = price_list_from_sheet(sheets, hidden, cells)
        if pl is None or pl.empty:
            st.info(t["pl_missing"])
            return
        st.caption(t["pl_hidden_note"].format(n=pl.attrs.get("skipped", 0), m=len(pl)))
        if not pl.attrs.get("skipped", 0):
            with st.expander("🔧 تشخيص الأصناف المخفية"):
                st.json({"hidden_rows_found": sorted(hidden), "cells_read": bool(cells), **price_sheet_diag(fb, name)})
        n_items, n_cats = len(pl), pl["Cat"].nunique()
        components.html(
            price_list_html(pl, f"Quotation_{datetime.now().strftime('%Y%m%d')}.png"),
            height=int(760 + 62 * n_items + 40 * n_cats),
            scrolling=False,
        )


# =========================================================
# 19. HALF-YEAR AND QUARTER ANALYSIS
# =========================================================

render_price_list()

st.markdown("<hr>", unsafe_allow_html=True)


# =========================================================
# 20. MONTH ANALYSIS + DAILY SALES
# =========================================================

month_col, daily_col = st.columns(2, gap="medium")

with month_col:
    month = render_panel_with_selector(
        title=t["month"],
        options=MONTHS,
        default_idx=10,
        year_df=year_data,
        filter_col="Month",
        key="month_choice",
        icon="📅"
    )
    # إجمالي المبيعات اليومية يظهر داخل تحليل الشهر أعلى المبيعات حسب المنطقة (إن لم يتوفر فهنا)
    totals_slot = _SLOTS.get("totals") or st.container()

with daily_col:
    statement_view = None  # الفترة المعروضة، تُستخدم في كشف حساب العملاء أسفل الجدول
    with st.container(key="card_daily"):
        st.markdown(f'<div class="panel-heading">📋 {t["daily"]}</div>', unsafe_allow_html=True)
        daily_df, daily_error = daily_data_from_sheet(sheets)

        if daily_error:
            st.error(daily_error)
        elif daily_df is None or daily_df.empty:
            st.warning("لا توجد بيانات مبيعات يومية صالحة في شيت Data.")
        else:
            year_daily = daily_df[daily_df["Year"] == int(year)].copy()
            selected_month_number = MONTHS.index(month) + 1
            period_nums = _SLOTS.get("months") or [selected_month_number]
            dy_filtered = year_daily[year_daily["Month_Num"].isin(period_nums)].copy()

            if year_daily.empty:
                st.info(f"لا توجد مبيعات مسجلة في عام {year}.")
            else:
                year_min = year_daily["Date_Only"].min()
                year_max = year_daily["Date_Only"].max()
                if dy_filtered.empty:
                    min_d, max_d = year_min, year_max
                else:
                    min_d = dy_filtered["Date_Only"].min()
                    max_d = dy_filtered["Date_Only"].max()

                is_holiday = len(period_nums) == 1 and (
                    (month in HOLIDAY_MONTHS)
                    or (selected_month_number < int(year_daily["Month_Num"].max()))
                )

                filter_mode = st.radio(
                    "طريقة العرض:",
                    ["الشهر كاملاً", "تاريخ محدد", "نطاق تاريخي"],
                    horizontal=True,
                    key="daily_filter_mode"
                )

                daily_view = dy_filtered.copy()

                if filter_mode == "تاريخ محدد":
                    selected_date = st.date_input(
                        "اختر اليوم المطلوب:",
                        value=max_d,
                        min_value=year_min,
                        max_value=year_max,
                        key=f"daily_single_date_{year}_{month}"
                    )
                    if selected_date:
                        daily_view = year_daily[year_daily["Date_Only"] == selected_date]

                elif filter_mode == "نطاق تاريخي":
                    presets = ["مخصص", "آخر 7 أيام", "آخر 30 يوماً", "الشهر المحدد", "السنة كاملة"]
                    preset = st.selectbox(
                        "اختصار سريع:",
                        presets,
                        key=f"daily_preset_{year}_{month}"
                    )

                    if preset == "آخر 7 أيام":
                        start_d, end_d = max(year_min, year_max - timedelta(days=6)), year_max
                    elif preset == "آخر 30 يوماً":
                        start_d, end_d = max(year_min, year_max - timedelta(days=29)), year_max
                    elif preset == "الشهر المحدد":
                        start_d, end_d = min_d, max_d
                    elif preset == "السنة كاملة":
                        start_d, end_d = year_min, year_max
                    else:
                        date_range = st.date_input(
                            "اختر نطاق التواريخ:",
                            value=(min_d, max_d),
                            min_value=year_min,
                            max_value=year_max,
                            key=f"daily_date_range_{year}_{month}"
                        )
                        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
                            start_d, end_d = date_range
                        else:
                            start_d, end_d = min_d, max_d
                            st.caption("ℹ️ اختر تاريخ النهاية لإكمال النطاق.")

                    daily_view = year_daily[
                        (year_daily["Date_Only"] >= start_d) &
                        (year_daily["Date_Only"] <= end_d)
                    ]
                    st.caption(f"📆 {start_d} ← {end_d}")

                if not daily_view.empty:
                    grouped_daily = (
                        daily_view.groupby("Date_Only", as_index=False)
                        .agg(
                            Sales_Count=("Amount", lambda s: s.notna().sum()),
                            Total_I_Sum=("Total_I", lambda s: s.sum(min_count=1)),
                            Customer_Count=("Customer_No", "nunique"),
                            Total_Amount=("Amount", lambda s: s.sum(min_count=1))
                        )
                        .sort_values("Date_Only", ascending=False)
                    )

                    display_daily = grouped_daily.rename(
                        columns={
                            "Date_Only": "التاريخ",
                            "Sales_Count": t["sales_count"],
                            "Total_I_Sum": t["total_i"],
                            "Customer_Count": t["customer_count"],
                            "Total_Amount": t["total_amount"]
                        }
                    )

                    format_dict = {
                        t["total_i"]: "{:,.0f}",
                        t["total_amount"]: "{:,.2f}"
                    }

                    st.dataframe(
                        display_daily.style.format(format_dict, na_rep="—"),
                        use_container_width=True,
                        hide_index=True,
                        height=260
                    )

                    with totals_slot:
                        with st.container(key="card_daily_totals"):
                            st.caption(f"📊 {t['daily_total']}")
                            m1, m2, m3 = st.columns(3)
                            m1.metric(t["active_customers"], f"{daily_view['Customer_No'].nunique():,}")
                            m2.metric(t["total_i"], f"{daily_view['Total_I'].sum(min_count=1):,.0f}")
                            m3.metric(t["total_amount"], num(daily_view["Amount"].sum(min_count=1)))

                    statement_view = daily_view
                else:
                    month_label = MONTH_AR[month] if lang == "ar" else month
                    if filter_mode == "الشهر كاملاً" and is_holiday:
                        st.markdown(
                            f'<div class="holiday-badge">🏖️ ({t["holiday"]}) — {t["holiday_note"]} {month_label}</div>',
                            unsafe_allow_html=True
                        )
                    elif filter_mode == "الشهر كاملاً":
                        st.info(f"{t['no_sales_yet']} {month_label}.")
                    else:
                        st.warning("لا توجد مبيعات في التاريخ المحدد.")

    # كشف حساب وفواتير وإجمالي كميات العملاء (تحت الجدول اليومي)
    if statement_view is not None and not statement_view.empty:
        render_customer_statement(daily_df, statement_view, year)


# =========================================================
# 21. ANALYTICAL TABLES
# =========================================================

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown(f'<div class="section-heading">📋 {t["tables"]}</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([
    "📅 Monthly Summary",
    "🛢️ Products Breakdown",
    "📆 Yearly Comparison"
])

with tab1:
    st.dataframe(
        style_table(month_summary.drop(columns=["Month_Num"], errors="ignore")),
        use_container_width=True,
        hide_index=True
    )

with tab2:
    product_quarter = summary(filtered, ["Product", "Quarter"])
    st.dataframe(
        style_table(product_quarter),
        use_container_width=True,
        hide_index=True
    )

with tab3:
    yearly = summary(data[data.Product.isin(chosen_products)], ["Year"])
    st.dataframe(
        style_table(yearly),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# 22. EXPORT REPORTS
# =========================================================

st.markdown(f'<div class="section-heading">📥 {t["export"]}</div>', unsafe_allow_html=True)

exports = {
    "Monthly_Summary": month_summary.drop(columns=["Month_Num"], errors="ignore"),
    "Half_Year": summary(year_data, ["Half"]),
    "Quarterly": summary(year_data, ["Quarter"]),
    "Products": product_summary,
    "Product_Quarter": product_quarter,
    "Yearly": yearly,
}

if daily_df is not None and not daily_df.empty:
    daily_export = daily_df.copy()
    daily_export["Parsed_Date"] = daily_export["Parsed_Date"].dt.strftime("%Y-%m-%d")
    exports["Daily_Sales"] = daily_export

st.download_button(
    "📥 " + t["download"],
    data=excel_bytes(exports),
    file_name=f"Sales_Analysis_{year}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True
)

st.markdown(f'<div class="app-footer">{t["footer"]}</div>', unsafe_allow_html=True)
