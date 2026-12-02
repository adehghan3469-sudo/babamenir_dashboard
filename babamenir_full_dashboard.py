"""
داشبورد تخصصی کشاورزی دفتر فنی بابامنیر
نسخه یکپارچه نهایی - شامل:
- هواشناسی زنده
- اخبار و تبلیغات
- خدمات فنی
- مشاور هوشمند
- ابزار کامل رسم پلیگون زمین + دانلود تصویر باکیفیت
- لایه Google Satellite + Esri + OSM
- موشن‌گرافی‌های الهام‌گرفته از طبیعت و کشاورزی
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import requests
from datetime import datetime
import random
import json
from io import BytesIO
import numpy as np

# کتابخانه‌های نقشه و مساحت
try:
    import folium
    from folium.plugins import Draw, MeasureControl
    from streamlit_folium import st_folium
    from shapely.geometry import Polygon
    from pyproj import Geod
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPolygon
    import contextily as ctx
    HAS_MAP = True
except ImportError:
    HAS_MAP = False

try:
    import jdatetime
    HAS_JDATETIME = True
except ImportError:
    HAS_JDATETIME = False

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, HRFlowable
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
    HAS_PDF = True
except ImportError:
    HAS_PDF = False


# -----------------------------
# تنظیمات صفحه
# -----------------------------
st.set_page_config(
    page_title="دفتر فنی بابامنیر | داشبورد تخصصی کشاورزی",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# موشن‌گرافی و استایل کشاورزی
# -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Vazirmatn', Tahoma, sans-serif !important;
    direction: rtl;
}

.main .block-container {
    padding-top: 1.2rem;
    padding-bottom: 2rem;
}

/* پس‌زمینه نرم مزرعه */
.stApp {
    background: linear-gradient(180deg, #f0f7f0 0%, #e8f5e9 40%, #f5faf5 100%);
}

/* سایدبار تیره کشاورزی */
div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1b4332 0%, #2d6a4f 100%);
}
div[data-testid="stSidebar"] * {
    color: #f1faee !important;
}
div[data-testid="stSidebar"] .stRadio label {
    font-size: 1.05rem !important;
}

/* ===== موشن‌گرافی گندم مواج ===== */
@keyframes wheat-sway {
    0%, 100% { transform: rotate(-2deg); }
    50% { transform: rotate(2deg); }
}
.wheat-icon {
    display: inline-block;
    animation: wheat-sway 3s ease-in-out infinite;
    transform-origin: bottom center;
    font-size: 1.6rem;
}

/* ===== موشن‌گرافی باران ===== */
@keyframes rain-fall {
    0% { transform: translateY(-10px); opacity: 0; }
    20% { opacity: 0.8; }
    100% { transform: translateY(40px); opacity: 0; }
}
.rain-drop {
    display: inline-block;
    width: 3px;
    height: 12px;
    background: linear-gradient(to bottom, transparent, #64b5f6);
    border-radius: 0 0 3px 3px;
    margin: 0 2px;
    animation: rain-fall 1.4s linear infinite;
}
.rain-drop:nth-child(2) { animation-delay: 0.3s; }
.rain-drop:nth-child(3) { animation-delay: 0.6s; }
.rain-drop:nth-child(4) { animation-delay: 0.9s; }

/* ===== رشد برگ ===== */
@keyframes leaf-grow {
    0% { transform: scale(0.7) rotate(-5deg); opacity: 0.6; }
    50% { transform: scale(1.05) rotate(3deg); opacity: 1; }
    100% { transform: scale(1) rotate(0deg); opacity: 1; }
}
.leaf-grow {
    display: inline-block;
    animation: leaf-grow 2.5s ease-in-out infinite;
}

/* ===== نبض نرم کارت ===== */
@keyframes soft-pulse {
    0%, 100% { box-shadow: 0 4px 18px rgba(45, 106, 79, 0.12); }
    50% { box-shadow: 0 8px 28px rgba(45, 106, 79, 0.22); }
}
.agri-card {
    background: white;
    border-radius: 18px;
    padding: 18px;
    border: 1px solid rgba(45, 106, 79, 0.12);
    animation: soft-pulse 4s ease-in-out infinite;
    transition: transform 0.3s ease;
}
.agri-card:hover {
    transform: translateY(-4px);
}

/* کارت اخبار با لرزش ملایم */
@keyframes news-shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-1.5px); }
    75% { transform: translateX(1.5px); }
}
.news-card {
    background: linear-gradient(135deg, #fff8e1, #fffde7);
    border-right: 5px solid #ff8f00;
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 10px;
    animation: news-shake 5s ease-in-out infinite;
}

/* متریک‌ها */
.metric-box {
    background: linear-gradient(145deg, #ffffff, #f1f8e9);
    border-radius: 14px;
    padding: 14px 10px;
    text-align: center;
    border: 1px solid #c8e6c9;
    box-shadow: 0 3px 12px rgba(0,0,0,0.05);
}
.metric-box .value {
    font-size: 1.45rem;
    font-weight: 800;
    color: #1b5e20;
}
.metric-box .label {
    font-size: 0.82rem;
    color: #558b2f;
    margin-top: 4px;
}

/* دکمه‌ها */
.stButton > button {
    border-radius: 12px !important;
    font-family: 'Vazirmatn' !important;
    font-weight: 600 !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(27, 94, 32, 0.25);
}

/* عنوان‌ها */
h1, h2, h3 {
    color: #1b4332 !important;
}

/* فوتر */
.footer-agri {
    text-align: center;
    padding: 20px;
    color: #558b2f;
    font-size: 0.9rem;
    border-top: 1px solid #c8e6c9;
    margin-top: 30px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# داده‌های ثابت
# -----------------------------
LOCATIONS = {
    "بابامنیر": {"lat": 30.07, "lon": 51.52},
    "نورآباد ممسنی": {"lat": 30.11, "lon": 51.52},
    "ماهور میلاتی": {"lat": 29.95, "lon": 51.45}
}

ADS = [
    {"title": "بذر گندم گواهی‌شده دیم", "desc": "مناسب منطقه بابامنیر با گواهی جهاد کشاورزی", "phone": "۰۹۱۷۴۸۰۸۷۵۵"},
    {"title": "کود اوره و سوپرفسفات", "desc": "تحویل در محل مزرعه با قیمت رقابتی", "phone": "۰۹۱۷۴۸۰۸۷۵۵"},
    {"title": "اجاره تراکتور و ادوات", "desc": "با راننده مجرب و شرایط مناسب", "phone": "۰۹۱۷۴۸۰۸۷۵۵"},
    {"title": "مشاوره رایگان کشت دیم", "desc": "توسط مهندس افشین دهقان", "phone": "۰۹۱۷۴۸۰۸۷۵۵"},
    {"title": "سموم و آفت‌کش مجاز", "desc": "با مشاوره مصرف صحیح", "phone": "۰۹۱۷۴۸۰۸۷۵۵"},
]

TECH_SERVICES = [
    {"icon": "📱", "title": "تعمیر گوشی", "desc": "چینی، سامسونگ، موتورولا"},
    {"icon": "🔧", "title": "تعمیر لوازم خانگی", "desc": "یخچال، آبگرمکن در محل"},
    {"icon": "🚜", "title": "تعمیر تراکتور", "desc": "موتور، گیربکس و ادوات"},
    {"icon": "⚡", "title": "جوشکاری سیار", "desc": "در محل مزرعه و خانه"},
    {"icon": "💡", "title": "برق و الکتروموتور", "desc": "چاه کشاورزی و آبیاری"},
    {"icon": "🌱", "title": "مشاوره کشاورزی", "desc": "کشت دیم، کود و سموم"},
]

NEWS_ITEMS = [
    {"title": "افزایش قیمت کود اوره و تأثیر آن بر کشت دیم", "source": "ایرنا", "time": "۲ ساعت پیش"},
    {"title": "تخصیص سهمیه سوخت تراکتور در فارس", "source": "ایسنا", "time": "۵ ساعت پیش"},
    {"title": "شرایط مناسب برای ادامه کشت گندم دیم", "source": "جهاد کشاورزی فارس", "time": "دیروز"},
    {"title": "توزیع بذر گواهی‌شده در نورآباد ممسنی", "source": "ایرنا فارس", "time": "دیروز"},
    {"title": "پیش‌بینی بارش‌های پراکنده هفته آینده", "source": "هواشناسی فارس", "time": "امروز"},
]

# -----------------------------
# توابع کمکی
# -----------------------------
def get_shamsi_date():
    if HAS_JDATETIME:
        now = jdatetime.datetime.now()
        days = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه", "شنبه", "یکشنبه"]
        return f"{days[now.weekday()]} {now.day} {now.j_months_fa[now.month-1]} {now.year}"
    return datetime.now().strftime("%Y-%m-%d")

@st.cache_data(ttl=1800)
def get_weather(lat, lon):
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,et0_fao_evapotranspiration",
            "timezone": "Asia/Tehran",
            "forecast_days": 7
        }
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def weather_code_to_text(code):
    mapping = {
        0: "صاف و آفتابی", 1: "عمدتاً صاف", 2: "نیمه‌ابری", 3: "ابری",
        45: "مه", 51: "باران ریز", 61: "باران سبک", 63: "باران متوسط",
        65: "باران شدید", 80: "رگبار", 95: "رعد و برق"
    }
    return mapping.get(code, "نامشخص")

def get_precip_color(prob):
    if prob is None or prob == 0:
        return "#81d4fa"
    elif prob < 30:
        return "#90a4ae"
    elif prob < 60:
        return "#546e7a"
    return "#37474f"

def generate_agri_alerts(weather):
    """تولید هشدارهای فوری کشاورزی بر اساس داده هواشناسی"""
    alerts = []
    if not weather:
        return alerts

    cur = weather.get("current", {})
    daily = weather.get("daily", {})

    temp = cur.get("temperature_2m")
    wind = cur.get("wind_speed_10m") or 0
    precip_now = cur.get("precipitation") or 0
    weather_code = cur.get("weather_code", 0)

    rain_probs = daily.get("precipitation_probability_max", []) or []
    rain_sums = daily.get("precipitation_sum", []) or []
    temp_mins = daily.get("temperature_2m_min", []) or []
    temp_maxs = daily.get("temperature_2m_max", []) or []
    et0_list = daily.get("et0_fao_evapotranspiration", []) or []

    today_rain_prob = rain_probs[0] if rain_probs else 0
    today_rain_sum = rain_sums[0] if rain_sums else 0

    if today_rain_prob >= 70 or today_rain_sum >= 10 or precip_now >= 2:
        alerts.append({
            "level": "خطر", "icon": "🌧️", "title": "هشدار بارش",
            "message": f"احتمال بارش امروز {today_rain_prob}% و مقدار حدود {today_rain_sum} میلی‌متر. از سم‌پاشی و کودپاشی خودداری کنید.",
            "action": "عملیات زراعی حساس را به تعویق بیندازید."
        })
    elif today_rain_prob >= 40:
        alerts.append({
            "level": "احتیاط", "icon": "🌦️", "title": "احتمال بارش",
            "message": f"احتمال بارش امروز {today_rain_prob}% است.",
            "action": "قبل از سم‌پاشی وضعیت را دوباره چک کنید."
        })

    if wind >= 40:
        alerts.append({
            "level": "خطر", "icon": "💨", "title": "باد شدید",
            "message": f"سرعت باد حدود {wind} کیلومتر بر ساعت. سم‌پاشی ممنوع.",
            "action": "از کار با سم‌پاش خودداری کنید."
        })
    elif wind >= 25:
        alerts.append({
            "level": "احتیاط", "icon": "🌬️", "title": "باد نسبتاً شدید",
            "message": f"سرعت باد {wind} کیلومتر بر ساعت.",
            "action": "سم‌پاشی را به ساعات آرام‌تر موکول کنید."
        })

    tonight_min = temp_mins[0] if temp_mins else None
    if tonight_min is not None and tonight_min <= 2:
        alerts.append({
            "level": "خطر", "icon": "❄️", "title": "خطر یخبندان",
            "message": f"حداقل دمای امشب حدود {tonight_min}°C. خطر سرمازدگی.",
            "action": "اقدامات محافظتی برای باغات را انجام دهید."
        })
    elif tonight_min is not None and tonight_min <= 5:
        alerts.append({
            "level": "احتیاط", "icon": "🥶", "title": "هوای سرد",
            "message": f"دمای حداقل حدود {tonight_min}°C پیش‌بینی می‌شود.",
            "action": "محصولات حساس را زیر نظر داشته باشید."
        })

    today_max = temp_maxs[0] if temp_maxs else temp
    if today_max is not None and today_max >= 38:
        alerts.append({
            "level": "خطر", "icon": "🔥", "title": "گرمای شدید",
            "message": f"دمای حداکثر حدود {today_max}°C.",
            "action": "آبیاری در ساعات خنک و پرهیز از کار در ظهر."
        })

    if weather_code in [95, 96, 99]:
        alerts.append({
            "level": "خطر", "icon": "⛈️", "title": "رعد و برق",
            "message": "احتمال رعد و برق وجود دارد.",
            "action": "از مزرعه خارج شوید. کار با ادوات فلزی ممنوع."
        })

    today_et0 = et0_list[0] if et0_list else None
    if today_et0 is not None and today_et0 >= 7:
        alerts.append({
            "level": "اطلاع", "icon": "💧", "title": "تبخیر-تعرق بالا",
            "message": f"ET0 امروز حدود {today_et0:.1f} میلی‌متر. نیاز آبی افزایش یافته.",
            "action": "آبیاری تکمیلی را در برنامه قرار دهید."
        })

    if not alerts:
        alerts.append({
            "level": "عادی", "icon": "✅", "title": "وضعیت پایدار",
            "message": "هشدار خاصی برای عملیات زراعی وجود ندارد.",
            "action": "طبق برنامه عادی کار کنید."
        })
    return alerts

def render_alerts(alerts):
    """نمایش کارت‌های هشدار با رنگ‌بندی"""
    level_colors = {
        "خطر": ("#c62828", "#ffebee"),
        "احتیاط": ("#ef6c00", "#fff3e0"),
        "اطلاع": ("#1565c0", "#e3f2fd"),
        "عادی": ("#2e7d32", "#e8f5e9")
    }
    for a in alerts:
        border, bg = level_colors.get(a["level"], ("#546e7a", "#eceff1"))
        st.markdown(f"""
        <div style="border-right:6px solid {border}; background:{bg}; padding:14px 16px; border-radius:10px; margin-bottom:10px;">
            <div style="font-size:1.15rem; font-weight:700; color:{border};">
                {a['icon']} {a['title']}
                <span style="font-size:0.8rem; background:{border}; color:white; padding:2px 8px; border-radius:6px; margin-right:8px;">{a['level']}</span>
            </div>
            <div style="margin-top:6px; color:#333;">{a['message']}</div>
            <div style="margin-top:6px; font-size:0.9rem; color:#555;"><b>اقدام پیشنهادی:</b> {a['action']}</div>
        </div>
        """, unsafe_allow_html=True)

if HAS_MAP:
    geod = Geod(ellps="WGS84")

    def calculate_area_hectares(coords):
        if len(coords) < 3:
            return 0.0
        lons, lats = zip(*coords)
        area, _ = geod.polygon_area_perimeter(lons, lats)
        return abs(area) / 10000

    def create_map_image(plots_data, farmer_name="", basemap="satellite"):
        if not plots_data:
            return None
        fig, ax = plt.subplots(1, 1, figsize=(13, 10), dpi=160)
        all_lons, all_lats = [], []
        colors = plt.cm.Set2(np.linspace(0, 1, max(len(plots_data), 1)))

        for idx, (pid, data) in enumerate(plots_data.items()):
            coords = data.get("coordinates", [])
            if len(coords) < 3:
                continue
            lons = [c[0] for c in coords]
            lats = [c[1] for c in coords]
            all_lons.extend(lons)
            all_lats.extend(lats)
            poly = MplPolygon(list(zip(lons, lats)), closed=True,
                              facecolor=colors[idx], edgecolor="#8B0000",
                              linewidth=2.6, alpha=0.55, zorder=5)
            ax.add_patch(poly)
            ax.text(np.mean(lons), np.mean(lats),
                    f"قطعه {pid}\n{data.get('area_hectares', 0):.2f} ha",
                    ha="center", va="center", fontsize=9, fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.9),
                    zorder=6)

        if not all_lons:
            plt.close(fig)
            return None

        margin = 0.002
        ax.set_xlim(min(all_lons) - margin, max(all_lons) + margin)
        ax.set_ylim(min(all_lats) - margin, max(all_lats) + margin)
        ax.set_axis_off()

        try:
            if basemap == "satellite":
                ctx.add_basemap(ax, crs="EPSG:4326",
                                source=ctx.providers.Esri.WorldImagery, zoom="auto")
            else:
                ctx.add_basemap(ax, crs="EPSG:4326",
                                source=ctx.providers.OpenStreetMap.Mapnik, zoom="auto")
        except Exception:
            pass

        ax.set_title(f"نقشه قطعات زمین — {farmer_name}", fontsize=14, fontweight="bold", pad=12)
        ax.text(0.01, 0.01, f"تاریخ: {get_shamsi_date()} | دفتر فنی بابامنیر",
                transform=ax.transAxes, fontsize=8,
                bbox=dict(boxstyle="round", facecolor="white", alpha=0.85))
        plt.tight_layout()
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=160, bbox_inches="tight", facecolor="white")
        buf.seek(0)
        plt.close(fig)
        return buf

def create_pdf_report(report_data, map_image_buf=None):
    """ایجاد گزارش PDF از اطلاعات کشاورز و قطعات"""
    if not HAS_PDF:
        return None

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm
    )

    styles = getSampleStyleSheet()
    # استایل‌های ساده (بدون فونت فارسی خاص برای سازگاری)
    title_style = ParagraphStyle(
        'TitleFa',
        parent=styles['Heading1'],
        fontSize=16,
        alignment=TA_CENTER,
        spaceAfter=12,
        textColor=colors.HexColor('#1b4332')
    )
    heading_style = ParagraphStyle(
        'HeadingFa',
        parent=styles['Heading2'],
        fontSize=12,
        alignment=TA_RIGHT,
        spaceBefore=10,
        spaceAfter=6,
        textColor=colors.HexColor('#2d6a4f')
    )
    normal_style = ParagraphStyle(
        'NormalFa',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_RIGHT,
        leading=14
    )
    center_style = ParagraphStyle(
        'CenterFa',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER
    )

    story = []
    farmer = report_data.get("farmer", {})
    plots = report_data.get("plots", {})

    # عنوان
    story.append(Paragraph("Agricultural Land Registration Report", title_style))
    story.append(Paragraph("Babamenir Technical Agricultural Office", center_style))
    story.append(Paragraph(f"Date: {farmer.get('registration_date', '')}", center_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#2d6a4f')))
    story.append(Spacer(1, 10))

    # اطلاعات کشاورز
    story.append(Paragraph("1. Farmer Information", heading_style))
    farmer_info = [
        ["Full Name", f"{farmer.get('first_name', '')} {farmer.get('last_name', '')}"],
        ["National ID", str(farmer.get('national_id', '—'))],
        ["Number of Plots", str(farmer.get('total_plots', '—'))],
        ["Claimed Area (ha)", f"{farmer.get('claimed_area_ha', 0):.2f}"],
        ["Calculated Area (ha)", f"{farmer.get('calculated_area_ha', 0):.4f}"],
    ]
    t = Table(farmer_info, colWidths=[6*cm, 10*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#d8f3dc')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1b4332')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#95d5b2')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    # جدول قطعات
    story.append(Paragraph("2. Plots Summary", heading_style))
    plot_header = ["Plot", "Village", "Crop", "Type", "Area (ha)"]
    plot_rows = [plot_header]
    for pid, d in plots.items():
        plot_rows.append([
            str(pid),
            str(d.get("village", "—"))[:20],
            str(d.get("crop", "—")),
            str(d.get("cultivation_type", "—")),
            f"{d.get('area_hectares', 0):.4f}"
        ])
    t2 = Table(plot_rows, colWidths=[2*cm, 4*cm, 3*cm, 3*cm, 3.5*cm])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d6a4f')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8faf9')),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#1b4332')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#95d5b2')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t2)
    story.append(Spacer(1, 12))

    # جزئیات هر قطعه
    story.append(Paragraph("3. Plot Details", heading_style))
    for pid, d in plots.items():
        story.append(Paragraph(f"Plot {pid} — {d.get('plot_name', '')}", ParagraphStyle(
            'PlotTitle', parent=normal_style, fontSize=10, textColor=colors.HexColor('#1b4332'), alignment=TA_LEFT
        )))
        details = (
            f"Village: {d.get('village', '—')} | "
            f"Crop: {d.get('crop', '—')} | "
            f"Type: {d.get('cultivation_type', '—')} | "
            f"Irrigation: {d.get('irrigation', '—')} | "
            f"Fertilizer: {d.get('fertilizer_kg_ha', 0)} kg/ha | "
            f"Seed: {d.get('seed_kg_ha', 0)} kg/ha | "
            f"Area: {d.get('area_hectares', 0):.4f} ha"
        )
        story.append(Paragraph(details, ParagraphStyle('Detail', parent=normal_style, fontSize=8, alignment=TA_LEFT)))
        if d.get("notes"):
            story.append(Paragraph(f"Notes: {d.get('notes')}", ParagraphStyle('Note', parent=normal_style, fontSize=8, alignment=TA_LEFT)))
        story.append(Spacer(1, 6))

    # تصویر نقشه
    if map_image_buf is not None:
        try:
            map_image_buf.seek(0)
            img = RLImage(map_image_buf, width=16*cm, height=11*cm)
            story.append(Spacer(1, 8))
            story.append(Paragraph("4. Map of Plots", heading_style))
            story.append(img)
        except Exception:
            pass

    # فوتر
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor('#95d5b2')))
    story.append(Paragraph(
        "Babamenir Technical Agricultural Office | Eng. Afshin Dehghan | WhatsApp: 09174808755",
        center_style
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer

# -----------------------------
# سایدبار
# -----------------------------
with st.sidebar:
    st.markdown("<div style='text-align:center; font-size:2.2rem;'>🌾</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center; color:#f1faee;'>دفتر فنی بابامنیر</h2>", unsafe_allow_html=True)
    st.caption("زیر نظر مهندس افشین دهقان")
    st.markdown("---")

    page = st.radio(
        "بخش‌های داشبورد",
        [
            "🏠 صفحه اصلی",
            "🌾 مزرعه من",
            "🌤️ هواشناسی",
            "🛠️ خدمات فنی",
            "📢 تبلیغات و اخبار",
            "💬 مشاور هوشمند"
        ],
        index=0
    )
    page = st.radio(
    "بخش‌های داشبورد",
    [
        page = st.radio(
    "بخش‌های داشبورد",
    [
        "🏠 صفحه اصلی",
        "🌾 مزرعه من",
        "📋 مدیریت مزرعه",
        "🌤️ هواشناسی",
        "🛠️ خدمات فنی",
        "📢 تبلیغات و اخبار",
        "💬 مشاور هوشمند"
    ],
    index=0
    )
    # =========================================================
# صفحه مدیریت مزرعه (فعالیت‌ها + زمین‌ها + تقویم زراعی)
# =========================================================
elif page == "🌾 مدیریت مزرعه":
    from supabase import create_client, Client

    # اتصال به Supabase
    try:
        supabase: Client = create_client(
            st.secrets["supabase"]["url"],
            st.secrets["supabase"]["key"]
        )
    except Exception as e:
        st.error("خطا در اتصال به Supabase. لطفاً Secrets را بررسی کنید.")
        st.stop()

    st.title("🌾 مدیریت مزرعه")
    st.caption("ثبت فعالیت‌ها • مدیریت زمین‌ها • تقویم زراعی")

    tab1, tab2, tab3 = st.tabs(["📋 فعالیت‌های روزانه", "🗺️ زمین‌ها و کرت‌ها", "📅 تقویم زراعی"])

    # ------------------------- تب ۱: فعالیت‌ها -------------------------
    with tab1:
        st.subheader("ثبت فعالیت جدید")
        with st.form("activity_form"):
            col1, col2 = st.columns(2)
            with col1:
                farmer_name = st.text_input("نام کشاورز")
                activity_type = st.selectbox("نوع فعالیت", ["کاشت", "سم‌پاشی", "کوددهی", "آبیاری", "برداشت", "شخم", "سایر"])
                crop_name = st.text_input("نام محصول")
            with col2:
                land_name = st.text_input("نام زمین / کرت")
                activity_date = st.date_input("تاریخ فعالیت")
                notes = st.text_area("توضیحات")
            
            if st.form_submit_button("ثبت فعالیت"):
                data = {
                    "farmer_name": farmer_name,
                    "activity_type": activity_type,
                    "crop_name": crop_name,
                    "land_name": land_name,
                    "activity_date": str(activity_date),
                    "notes": notes
                }
                try:
                    supabase.table("farm_activities").insert(data).execute()
                    st.success("فعالیت با موفقیت ثبت شد.")
                except Exception as e:
                    st.error(f"خطا در ثبت: {e}")

        st.markdown("---")
        st.subheader("آخرین فعالیت‌ها")
        try:
            res = supabase.table("farm_activities").select("*").order("created_at", desc=True).limit(20).execute()
            if res.data:
                st.dataframe(res.data, use_container_width=True)
            else:
                st.info("هنوز فعالیتی ثبت نشده است.")
        except Exception as e:
            st.warning(f"خطا در دریافت داده‌ها: {e}")

    # ------------------------- تب ۲: زمین‌ها -------------------------
    with tab2:
        st.subheader("ثبت زمین جدید")
        with st.form("land_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("نام زمین")
                owner_name = st.text_input("نام مالک")
                area_hectare = st.number_input("مساحت (هکتار)", min_value=0.0, step=0.1)
            with col2:
                location = st.selectbox("منطقه", ["بابامنیر", "نورآباد ممسنی", "ماهور میلاتی", "سایر"])
                crop_current = st.text_input("کشت فعلی")
                coordinates = st.text_input("مختصات (اختیاری)")
            notes = st.text_area("توضیحات")
            
            if st.form_submit_button("ثبت زمین"):
                data = {
                    "name": name,
                    "owner_name": owner_name,
                    "area_hectare": area_hectare,
                    "location": location,
                    "crop_current": crop_current,
                    "coordinates": coordinates,
                    "notes": notes
                }
                try:
                    supabase.table("lands").insert(data).execute()
                    st.success("زمین با موفقیت ثبت شد.")
                except Exception as e:
                    st.error(f"خطا در ثبت: {e}")

        st.markdown("---")
        st.subheader("لیست زمین‌ها")
        try:
            res = supabase.table("lands").select("*").order("created_at", desc=True).execute()
            if res.data:
                st.dataframe(res.data, use_container_width=True)
            else:
                st.info("هنوز زمینی ثبت نشده است.")
        except Exception as e:
            st.warning(f"خطا در دریافت داده‌ها: {e}")

    # ------------------------- تب ۳: تقویم زراعی -------------------------
    with tab3:
        st.subheader("تقویم زراعی منطقه")
        try:
            res = supabase.table("crop_calendar").select("*").order("crop_name").execute()
            if res.data:
                st.dataframe(res.data, use_container_width=True)
            else:
                st.info("هنوز داده‌ای در تقویم زراعی ثبت نشده است.")
                st.markdown("می‌توانید از SQL Editor چند رکورد نمونه اضافه کنید.")
        except Exception as e:
            st.warning(f"خطا در دریافت داده‌ها: {e}")

        with st.expander("افزودن محصول جدید به تقویم"):
            with st.form("calendar_form"):
                crop_name = st.text_input("نام محصول")
                region = st.text_input("منطقه", value="بابامنیر")
                col1, col2 = st.columns(2)
                with col1:
                    planting_start = st.text_input("شروع کاشت (مثلاً آبان)")
                    planting_end = st.text_input("پایان کاشت")
                with col2:
                    harvest_start = st.text_input("شروع برداشت")
                    harvest_end = st.text_input("پایان برداشت")
                notes = st.text_area("توضیحات")
                
                if st.form_submit_button("ثبت در تقویم"):
                    data = {
                        "crop_name": crop_name,
                        "region": region,
                        "planting_start": planting_start,
                        "planting_end": planting_end,
                        "harvest_start": harvest_start,
                        "harvest_end": harvest_end,
                        "notes": notes
                    }
                    try:
                        supabase.table("crop_calendar").insert(data).execute()
                        st.success("با موفقیت ثبت شد.")
                    except Exception as e:
                        st.error(f"خطا: {e}")

    st.markdown("---")
    st.markdown("**تماس سریع**")
    st.markdown("واتساپ: ۰۹۱۷۴۸۰۸۷۵۵")
    st.markdown("ایتا / روبیکا: @a.d3469")
    st.markdown(f"<small>{get_shamsi_date()}</small>", unsafe_allow_html=True)

# -----------------------------
# صفحه اصلی
# -----------------------------
if page == "🏠 صفحه اصلی":
    st.markdown("<h1><span class='wheat-icon'>🌾</span> داشبورد تخصصی کشاورزی بابامنیر</h1>", unsafe_allow_html=True)
    st.caption("گزارش روزانه • هواشناسی • ثبت زمین • خدمات فنی")

    # هواشناسی خلاصه
    loc = st.selectbox("انتخاب منطقه", list(LOCATIONS.keys()), key="home_loc")
    weather = get_weather(LOCATIONS[loc]["lat"], LOCATIONS[loc]["lon"])

    if weather and "current" in weather:
        cur = weather["current"]
        daily = weather.get("daily", {})
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""
            <div class="metric-box">
                <div class="value">{cur.get('temperature_2m', '—')}°</div>
                <div class="label">دمای فعلی</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            tmax = daily.get("temperature_2m_max", [None])[0]
            tmin = daily.get("temperature_2m_min", [None])[0]
            st.markdown(f"""
            <div class="metric-box">
                <div class="value">{tmin or '—'} / {tmax or '—'}</div>
                <div class="label">حداقل / حداکثر</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            rain_prob = daily.get("precipitation_probability_max", [0])[0]
            st.markdown(f"""
            <div class="metric-box">
                <div class="value">{rain_prob or 0}%</div>
                <div class="label"><span class="rain-drop"></span><span class="rain-drop"></span> احتمال بارش</div>
            </div>
            """, unsafe_allow_html=True)
        with col4:
            st.markdown(f"""
            <div class="metric-box">
                <div class="value">{cur.get('relative_humidity_2m', '—')}%</div>
                <div class="label">رطوبت</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"**وضعیت آسمان:** {weather_code_to_text(cur.get('weather_code', 0))}")

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### <span class='leaf-grow'>🌱</span> نکات روز", unsafe_allow_html=True)
        st.markdown("""
        <div class="agri-card">
            • قبل از سم‌پاشی باد و بارش را چک کنید<br>
            • آبیاری در ساعات خنک راندمان بالاتری دارد<br>
            • بذر گواهی‌شده درصد سبز شدن را بالا می‌برد<br>
            • کوددهی بر اساس آزمایش خاک توصیه می‌شود
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("### 📢 آخرین تبلیغات")
        ad = random.choice(ADS)
        st.markdown(f"""
        <div class="agri-card">
            <strong>{ad['title']}</strong><br>
            {ad['desc']}<br>
            <small>تماس: {ad['phone']}</small>
        </div>
        """, unsafe_allow_html=True)

# -----------------------------
# هواشناسی کامل
# -----------------------------
elif page == "🌤️ هواشناسی":
    st.markdown("<h1>🌤️ هواشناسی و هشدارهای فوری</h1>", unsafe_allow_html=True)
    loc = st.selectbox("منطقه", list(LOCATIONS.keys()), key="weather_loc")
    weather = get_weather(LOCATIONS[loc]["lat"], LOCATIONS[loc]["lon"])

    if weather:
        cur = weather["current"]
        daily = weather.get("daily", {})

        # ----- هشدارهای فوری کشاورزی -----
        st.subheader("🚨 هشدارهای هواشناسی و کشاورزی")
        alerts = generate_agri_alerts(weather)
        render_alerts(alerts)

        st.markdown("---")
        st.markdown(f"### وضعیت فعلی — {loc}")
        cols = st.columns(5)
        metrics = [
            ("دما", f"{cur.get('temperature_2m', '—')} °C"),
            ("رطوبت", f"{cur.get('relative_humidity_2m', '—')} %"),
            ("باد", f"{cur.get('wind_speed_10m', '—')} km/h"),
            ("بارش فعلی", f"{cur.get('precipitation', 0)} mm"),
            ("وضعیت", weather_code_to_text(cur.get('weather_code', 0)))
        ]
        for col, (label, value) in zip(cols, metrics):
            col.metric(label, value)

        rain_prob = daily.get("precipitation_probability_max", [0])[0] or 0
        color = get_precip_color(rain_prob)
        st.markdown(f"""
        <div style="background:{color}; color:white; padding:12px; border-radius:12px; text-align:center; font-weight:600; margin:12px 0;">
            احتمال بارش امروز: {rain_prob}%
        </div>
        """, unsafe_allow_html=True)

        if "time" in daily:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily["time"], y=daily.get("temperature_2m_max", []),
                name="حداکثر", line=dict(color="#e53935", width=2)
            ))
            fig.add_trace(go.Scatter(
                x=daily["time"], y=daily.get("temperature_2m_min", []),
                name="حداقل", line=dict(color="#1e88e5", width=2)
            ))
            fig.update_layout(
                title="پیش‌بینی دمای ۷ روز آینده",
                xaxis_title="تاریخ",
                yaxis_title="دما (°C)",
                template="plotly_white",
                height=380,
                font=dict(family="Vazirmatn")
            )
            st.plotly_chart(fig, use_container_width=True)

        # لینک به منابع رسمی
        st.markdown("---")
        st.markdown("### 📢 منابع هشدار رسمی")
        st.info("""
        **هشدارهای رسمی سازمان هواشناسی کشور (IRIMO):**  
        - سایت: [irimo.ir](https://www.irimo.ir)  
        - کانال تلگرام رسمی: [@IRIMO_NEWS](https://t.me/IRIMO_NEWS)  

        برای هشدارهای رسمی Google Weather Alerts (نیاز به کلید API) می‌توان در آینده متصل شد.
        """)
    else:
        st.warning("در حال حاضر داده هواشناسی در دسترس نیست. لطفاً بعداً تلاش کنید.")

# -----------------------------
# مزرعه من - بخش اصلی مدیریت زمین
# -----------------------------
elif page == "🌾 مزرعه من":
    st.markdown("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">
        <img src="data:image/png;base64," id="wheat-icon" style="height:48px;display:none;">
        <h1 style="margin:0;">🌾 مزرعه من</h1>
    </div>
    """, unsafe_allow_html=True)
    st.caption("ترسیم دقیق زمین روی نقشه ماهواره‌ای + محاسبه تبخیر-تعرق + ثبت اطلاعات کشت + دانلود")

    if not HAS_MAP:
        st.error("کتابخانه‌های نقشه نصب نیستند. دستور زیر را اجرا کنید:")
        st.code("pip install folium streamlit-folium shapely pyproj matplotlib contextily")
        st.stop()

    # ----- ۰. هشدار + تبخیر-تعرق -----
    farm_loc = st.selectbox("منطقه مزرعه", list(LOCATIONS.keys()), key="farm_loc")
    farm_weather = get_weather(LOCATIONS[farm_loc]["lat"], LOCATIONS[farm_loc]["lon"])

    st.subheader("🚨 هشدارهای فوری مزرعه")
    if farm_weather:
        farm_alerts = generate_agri_alerts(farm_weather)
        # فقط هشدارهای مهم را نشان بده
        important = [a for a in farm_alerts if a["level"] in ("خطر", "احتیاط")]
        if important:
            render_alerts(important)
        else:
            st.success("✅ وضعیت هوا برای عملیات زراعی مناسب است.")
    else:
        st.warning("داده هواشناسی در دسترس نیست.")

    st.subheader("وضعیت اقلیمی و تبخیر-تعرق (ET0)")
    if farm_weather and "daily" in farm_weather:
        daily = farm_weather["daily"]
        et0_list = daily.get("et0_fao_evapotranspiration", [])
        today_et0 = et0_list[0] if et0_list else None
        col_et1, col_et2, col_et3 = st.columns(3)
        with col_et1:
            st.metric("تبخیر-تعرق امروز (ET0)", f"{today_et0:.2f} mm" if today_et0 is not None else "—")
        with col_et2:
            avg_et = sum(et0_list[:7]) / len(et0_list[:7]) if et0_list else 0
            st.metric("میانگین ۷ روزه ET0", f"{avg_et:.2f} mm")
        with col_et3:
            st.metric("منبع داده", "Open-Meteo (ماهواره‌ای + مدل)")
        st.caption("ET0 بر اساس معادله فائو محاسبه شده و از داده‌های ماهواره‌ای و مدل‌های هواشناسی تأمین می‌شود.")
    else:
        st.warning("در حال حاضر داده تبخیر-تعرق در دسترس نیست. اتصال اینترنت را بررسی کنید.")

    st.markdown("---")

    # ----- ۱. اطلاعات کشاورز -----
    with st.expander("۱. اطلاعات کشاورز / بهره‌بردار", expanded=True):
        c1, c2, c3 = st.columns(3)
        first_name = c1.text_input("نام *", placeholder="علی")
        last_name = c2.text_input("نام خانوادگی *", placeholder="محمدی")
        national_id = c3.text_input("کد ملی *", max_chars=10, placeholder="۱۰ رقم")
        c4, c5 = st.columns(2)
        num_plots = c4.number_input("تعداد قطعات زمین", min_value=1, max_value=20, value=1)
        total_claimed = c5.number_input("مساحت کل ادعا شده (هکتار)", min_value=0.0, step=0.1, format="%.2f")

    if "plots_data" not in st.session_state:
        st.session_state.plots_data = {}
    if "current_plot" not in st.session_state:
        st.session_state.current_plot = 1

    current_plot = st.selectbox(
        "قطعه فعال برای رسم و ثبت اطلاعات",
        list(range(1, num_plots + 1)),
        index=min(st.session_state.current_plot - 1, num_plots - 1),
        format_func=lambda x: f"قطعه شماره {x}"
    )
    st.session_state.current_plot = current_plot

    # ----- ۲. فرم کامل اطلاعات کشت (قبل از نقشه تا همیشه دیده شود) -----
    st.markdown("---")
    st.subheader(f"۲. اطلاعات کشت قطعه {current_plot}")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        plot_name = st.text_input("نام / شماره عرفی قطعه", key=f"pn{current_plot}", placeholder="مثلاً قطعه شمالی")
        village = st.text_input("روستا / آبادی *", key=f"v{current_plot}", placeholder="نام روستا")
        planting_date = st.date_input("تاریخ کاشت", key=f"d{current_plot}")
    with col_b:
        cult_type = st.selectbox("نوع کشت *", ["دیم", "آبی", "آیش"], key=f"ct{current_plot}")
        crop = st.selectbox("نوع محصول *", ["گندم", "جو", "عدس", "نخود", "یونجه", "باغ", "ذرت", "سایر"], key=f"c{current_plot}")
        irrigation = st.selectbox("نحوه آبیاری", ["بدون آبیاری (دیم)", "نشتی", "بارانی", "قطره‌ای", "غرقابی", "سایر"], key=f"ir{current_plot}")
    with col_c:
        tools = st.text_input("ادوات استفاده‌شده", key=f"t{current_plot}", placeholder="تراکتور + دیسک + بذرکار")
        fertilizer = st.number_input("کود شیمیایی (کیلو در هکتار)", min_value=0.0, step=5.0, key=f"f{current_plot}")
        seed = st.number_input("بذر مصرفی (کیلو در هکتار)", min_value=0.0, step=5.0, key=f"s{current_plot}")

    notes = st.text_area("توضیحات تکمیلی قطعه", key=f"n{current_plot}", height=70, placeholder="نوع خاک، شیب، مشکلات و ...")

    # ----- ۳. نقشه با زوم پایدار (شبیه سامکا) -----
    st.markdown("---")
    st.subheader(f"۳. ترسیم پلیگون قطعه {current_plot}")
    st.info("""
    **راهنمای ترسیم (مشابه سامکا):**  
    ۱. لایه **Google Satellite** یا **Esri** را انتخاب کنید.  
    ۲. تا جایی زوم کنید که مرز قطعه و حاشیه جاده/مزرعه واضح شود (معمولاً سطح ۱۵ تا ۱۸).  
    ۳. از ابزار چندضلعی (Polygon) استفاده کنید و نقاط را یکی‌یکی کلیک کنید.  
    ۴. نقطه آخر را روی نقطه اول بگذارید تا بسته شود.  
    ۵. پس از رسم، مساحت خودکار محاسبه می‌شود.
    """)

    # نقشه با لایه ماهواره‌ای پیش‌فرض (Google Satellite)
    m = folium.Map(
        location=[LOCATIONS[farm_loc]["lat"], LOCATIONS[farm_loc]["lon"]],
        zoom_start=15,
        max_zoom=19,
        min_zoom=10,
        tiles=None,
        control_scale=True,
        prefer_canvas=True
    )

    # لایه پیش‌فرض: Google Satellite
    google_sat = folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
        attr="Google",
        name="Google Satellite (پیش‌فرض)",
        max_zoom=19,
        max_native_zoom=19,
        overlay=False,
        control=True,
        show=True
    )
    google_sat.add_to(m)

    # Esri Imagery
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Esri World Imagery",
        max_zoom=19,
        max_native_zoom=19,
        overlay=False,
        control=True
    ).add_to(m)

    # OpenStreetMap برای دیدن جاده‌ها
    folium.TileLayer(
        tiles="OpenStreetMap",
        name="نقشه خیابانی (حاشیه جاده)",
        max_zoom=19,
        overlay=False,
        control=True
    ).add_to(m)

    # ابزار رسم
    Draw(
        export=False,
        position="topleft",
        draw_options={
            "polyline": False,
            "rectangle": True,
            "circle": False,
            "circlemarker": False,
            "marker": False,
            "polygon": {
                "allowIntersection": False,
                "showArea": True,
                "metric": ["ha", "m"]
            }
        },
        edit_options={"edit": True, "remove": True}
    ).add_to(m)

    MeasureControl(position="bottomleft", primary_length_unit="meters", primary_area_unit="hectares").add_to(m)
    folium.LayerControl(position="topright").add_to(m)

    # نمایش نقشه
    map_data = st_folium(
        m,
        width="100%",
        height=620,
        returned_objects=["all_drawings", "last_active_drawing"],
        key=f"map_plot_{current_plot}"
    )

    # پردازش پلیگون
    if map_data and map_data.get("all_drawings"):
        drawings = map_data["all_drawings"]
        if drawings:
            last = drawings[-1]
            geom = last.get("geometry", {})
            if geom.get("type") == "Polygon":
                coords = geom["coordinates"][0]
                if coords and coords[0] != coords[-1]:
                    coords = coords + [coords[0]]
                area_ha = calculate_area_hectares(coords)

                # ذخیره کامل اطلاعات
                st.session_state.plots_data[current_plot] = {
                    "plot_name": plot_name,
                    "village": village,
                    "planting_date": str(planting_date),
                    "cultivation_type": cult_type,
                    "crop": crop,
                    "irrigation": irrigation,
                    "tools": tools,
                    "fertilizer_kg_ha": fertilizer,
                    "seed_kg_ha": seed,
                    "notes": notes,
                    "coordinates": coords,
                    "area_hectares": round(area_ha, 4)
                }
                st.success(f"✅ قطعه {current_plot} با موفقیت ثبت شد | مساحت محاسبه‌شده: **{area_ha:.4f} هکتار**")

    # اگر قبلاً رسم شده، اطلاعات را به‌روز نگه دار
    elif current_plot in st.session_state.plots_data:
        st.session_state.plots_data[current_plot].update({
            "plot_name": plot_name,
            "village": village,
            "planting_date": str(planting_date),
            "cultivation_type": cult_type,
            "crop": crop,
            "irrigation": irrigation,
            "tools": tools,
            "fertilizer_kg_ha": fertilizer,
            "seed_kg_ha": seed,
            "notes": notes
        })

    # ----- ۴. خلاصه و دانلود -----
    if st.session_state.plots_data:
        st.markdown("---")
        st.subheader("۴. خلاصه قطعات ثبت‌شده و دانلود")

        summary_rows = []
        total = 0.0
        for pid, d in st.session_state.plots_data.items():
            area = d.get("area_hectares", 0)
            total += area
            summary_rows.append({
                "قطعه": pid,
                "نام عرفی": d.get("plot_name", "—"),
                "روستا": d.get("village", "—"),
                "محصول": d.get("crop", "—"),
                "نوع کشت": d.get("cultivation_type", "—"),
                "مساحت (هکتار)": area
            })
        st.dataframe(summary_rows, use_container_width=True)
        st.metric("مساحت کل محاسبه‌شده از پلیگون‌ها", f"{total:.4f} هکتار")

        report = {
            "farmer": {
                "first_name": first_name,
                "last_name": last_name,
                "national_id": national_id,
                "total_plots": num_plots,
                "claimed_area_ha": total_claimed,
                "calculated_area_ha": round(total, 4),
                "registration_date": get_shamsi_date()
            },
            "plots": st.session_state.plots_data
        }

        farmer_name = f"{first_name} {last_name}".strip() or "کشاورز"
        img_buf = create_map_image(st.session_state.plots_data, farmer_name, "satellite")

        col_dl1, col_dl2, col_dl3 = st.columns(3)
        with col_dl1:
            st.download_button(
                "📥 دانلود JSON",
                data=json.dumps(report, ensure_ascii=False, indent=2),
                file_name=f"land_{national_id or 'report'}_{get_shamsi_date().replace('/', '-')}.json",
                mime="application/json",
                use_container_width=True
            )
        with col_dl2:
            if img_buf:
                st.download_button(
                    "🖼️ دانلود تصویر نقشه (PNG)",
                    data=img_buf,
                    file_name=f"map_{national_id or 'plot'}_{get_shamsi_date().replace('/', '-')}.png",
                    mime="image/png",
                    use_container_width=True
                )
            else:
                st.button("🖼️ تصویر در دسترس نیست", disabled=True, use_container_width=True)
        with col_dl3:
            if HAS_PDF:
                pdf_buf = create_pdf_report(report, img_buf)
                if pdf_buf:
                    st.download_button(
                        "📄 دانلود گزارش PDF",
                        data=pdf_buf,
                        file_name=f"report_{national_id or 'farm'}_{get_shamsi_date().replace('/', '-')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                else:
                    st.button("📄 خطا در ساخت PDF", disabled=True, use_container_width=True)
            else:
                st.button("📄 reportlab نصب نیست", disabled=True, use_container_width=True)

        if img_buf:
            with st.expander("پیش‌نمایش تصویر نقشه"):
                st.image(img_buf, use_container_width=True)
    else:
        st.warning("هنوز هیچ پلیگونی رسم نشده. ابتدا روی نقشه قطعه را ترسیم کنید.")

# -----------------------------
# خدمات فنی
# -----------------------------
elif page == "🛠️ خدمات فنی":
    st.markdown("<h1>🛠️ خدمات دفتر فنی ماهور</h1>", unsafe_allow_html=True)
    cols = st.columns(3)
    for i, svc in enumerate(TECH_SERVICES):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="agri-card" style="text-align:center; min-height:150px;">
                <div style="font-size:2.2rem;">{svc['icon']}</div>
                <strong>{svc['title']}</strong><br>
                <small>{svc['desc']}</small>
            </div>
            """, unsafe_allow_html=True)
    st.markdown("---")
    st.info("برای درخواست خدمات با واتساپ ۰۹۱۷۴۸۰۸۷۵۵ یا تلگرام @ad34341369 در ارتباط باشید.")

# -----------------------------
# تبلیغات و اخبار
# -----------------------------
elif page == "📢 تبلیغات و اخبار":
    st.markdown("<h1>📢 تبلیغات محلی و اخبار کشاورزی</h1>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["اخبار", "تبلیغات"])
    with tab1:
        for news in NEWS_ITEMS:
            st.markdown(f"""
            <div class="news-card">
                <strong>{news['title']}</strong><br>
                <small>{news['source']} • {news['time']}</small>
            </div>
            """, unsafe_allow_html=True)
    with tab2:
        for ad in ADS:
            st.markdown(f"""
            <div class="agri-card">
                <strong>{ad['title']}</strong><br>
                {ad['desc']}<br>
                <small>📞 {ad['phone']}</small>
            </div>
            """, unsafe_allow_html=True)

# -----------------------------
# مشاور هوشمند با Grok واقعی
# -----------------------------
elif page == "💬 مشاور هوشمند":
    st.markdown("<h1>💬 مشاور هوشمند کشاورزی (Grok)</h1>", unsafe_allow_html=True)
    st.info("سوالات خود را در مورد کشت دیم، کود، سم، زمان کاشت، بیماری‌ها و مدیریت مزرعه بپرسید. پاسخ‌ها توسط Grok ارائه می‌شود.")

    # مدیریت کلید API
    with st.expander("⚙️ تنظیمات API کلید Grok (xAI)", expanded=False):
        st.markdown("""
        برای استفاده از پاسخ‌های واقعی Grok:
        1. به [console.x.ai](https://console.x.ai) بروید و API Key بسازید.
        2. کلید را در بخش Secrets استریملیت (`XAI_API_KEY`) قرار دهید  
           یا در کادر زیر وارد کنید (فقط برای تست محلی).
        """)
        manual_key = st.text_input("کلید API (اختیاری - برای تست)", type="password", key="manual_xai_key")

    def get_grok_client():
        """ایجاد کلاینت Grok از Secrets یا ورودی دستی"""
        try:
            from openai import OpenAI
        except ImportError:
            st.error("کتابخانه openai نصب نیست. دستور: pip install openai")
            return None

        api_key = None
        # اول از Secrets
        try:
            api_key = st.secrets.get("XAI_API_KEY", None)
        except Exception:
            pass
        # سپس از ورودی دستی
        if not api_key and manual_key:
            api_key = manual_key.strip()

        if not api_key:
            return None

        return OpenAI(
            api_key=api_key,
            base_url="https://api.x.ai/v1"
        )

    def call_grok(question: str, history: list = None) -> str:
        """فراخوانی واقعی Grok با زمینه کشاورزی بابامنیر"""
        client = get_grok_client()
        if client is None:
            return None

        system_prompt = """تو یک مشاور متخصص کشاورزی هستی که برای منطقه بابامنیر، نورآباد ممسنی و ماهور میلاتی در استان فارس فعالیت می‌کنی.
تخصص تو: کشت دیم و آبی گندم، جو، عدس، نخود، یونجه و باغات، مدیریت کود و سم، زمان‌بندی کاشت و داشت، مقابله با آفات و بیماری‌ها، و توصیه‌های عملی برای کشاورزان محلی.
پاسخ‌ها را به زبان فارسی ساده، دقیق و کاربردی بده. اگر اطلاعات کافی نداری، صادقانه بگو و پیشنهاد تماس با کارشناس بده.
همیشه واحدها را به صورت کیلو در هکتار و تاریخ‌ها را شمسی در نظر بگیر."""

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            for msg in history[-8:]:  # آخرین ۸ پیام برای حفظ زمینه
                messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": question})

        try:
            response = client.chat.completions.create(
                model="grok-3",          # یا grok-3-mini / grok-2 در صورت نیاز
                messages=messages,
                temperature=0.5,
                max_tokens=1200
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"خطا در ارتباط با Grok: {str(e)}"

    # تاریخچه چت
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    question = st.chat_input("سوال کشاورزی خود را بنویسید...")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})

        with st.spinner("در حال دریافت پاسخ از Grok..."):
            answer = call_grok(question, st.session_state.chat_history)

        if answer is None:
            # پاسخ پشتیبان قاعده‌مند اگر کلید نباشد
            q = question.lower()
            if any(w in q for w in ["کود", "اوره", "فسفات"]):
                answer = "برای گندم دیم معمولاً ۵۰–۸۰ کیلو اوره و ۴۰–۶۰ کیلو سوپرفسفات در هکتار توصیه می‌شود. بهتر است بر اساس آزمایش خاک تنظیم شود.\n\n(برای پاسخ دقیق‌تر کلید API گروک را تنظیم کنید)"
            elif any(w in q for w in ["بذر", "گندم", "جو"]):
                answer = "بذر گواهی‌شده گندم دیم با نرخ ۱۲۰–۱۵۰ کیلو در هکتار و جو حدود ۱۰۰–۱۳۰ کیلو در هکتار مناسب است. عمق کاشت ۳–۵ سانتی‌متر توصیه می‌شود."
            elif any(w in q for w in ["باران", "بارش", "آبیاری"]):
                answer = "قبل از سم‌پاشی و کود سرک، پیش‌بینی بارش را چک کنید. آبیاری تکمیلی در مراحل حساس رشد می‌تواند عملکرد را افزایش دهد."
            else:
                answer = "کلید API گروک تنظیم نشده است. لطفاً در بخش تنظیمات بالا کلید را وارد کنید یا آن را در Streamlit Secrets با نام XAI_API_KEY قرار دهید.\n\nدر غیر این صورت با مهندس افشین دهقان (۰۹۱۷۴۸۰۸۷۵۵) تماس بگیرید."

        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

# -----------------------------
# فوتر
# -----------------------------
st.markdown("""
<div class="footer-agri">
    🌾 دفتر فنی و مهندسی کشاورزی ماهور — بابامنیر<br>
    زیر نظر مهندس افشین دهقان | واتساپ: ۰۹۱۷۴۸۰۸۷۵۵
</div>
""", unsafe_allow_html=True)
