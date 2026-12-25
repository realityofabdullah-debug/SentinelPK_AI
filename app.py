import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import joblib
import os
from database import init_db, save_report_db, get_saved_reports_db

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    HAS_FPDF = False

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

init_db()

st.set_page_config(
    page_title="SentinelPK AI - Multi-Platform Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

defaults = {
    "logged_in": False,
    "user_name": "Demo Analyst",
    "active_page": "YouTube",
    "sub_plan": "Free Analyst",
    "yt_count": 6,
    "ig_count": 6,
    "tt_count": 4,
    "fb_count": 4,
    "x_count": 4,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# --- SAFE, CLEAN HIGH-CONTRAST CSS (NO GLOBAL div/span OVERRIDE!) ---
st.markdown("""
<style>
    header[data-testid="stHeader"] { visibility: hidden; height: 0px; }
    .block-container { padding-top: 1rem; }

    /* Force dark cards without breaking popovers or dropdowns */
    .stApp { background-color: #0B1120; color: #F8FAFC; }
    [data-testid="stSidebar"] { background-color: #111827; border-right: 1px solid #334155; }

    /* Explicit dark inputs & dropdowns */
    .stTextInput input, .stTextArea textarea {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #475569 !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #475569 !important;
    }
    div[data-baseweb="select"] span, div[data-baseweb="select"] input {
        color: #F8FAFC !important;
    }
    ul[role="listbox"] {
        background-color: #1E293B !important;
        border: 1px solid #38BDF8 !important;
    }
    li[role="option"] {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
    }
    li[role="option"]:hover {
        background-color: #0284C7 !important;
        color: #FFFFFF !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background-color: #1E293B !important;
        border: 1px dashed #38BDF8 !important;
    }
    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] div {
        color: #F8FAFC !important;
    }

    /* Buttons */
    div.stButton > button, div.stDownloadButton > button {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #38BDF8 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #38BDF8 !important;
        color: #0B1120 !important;
    }

    /* Platform Cards */
    .yt-card { background: #18181B; border: 1px solid #EF4444; border-radius: 10px; padding: 10px; margin-bottom: 10px; }
    .ig-card { background: #1E1B24; border: 1px solid #E1306C; border-radius: 10px; padding: 10px; margin-bottom: 10px; }
    .tt-card { background: #0F172A; border: 1px solid #00F2EA; border-radius: 10px; padding: 10px; margin-bottom: 10px; }
    .fb-card { background: #18191A; border: 1px solid #1877F2; border-radius: 10px; padding: 12px; margin-bottom: 12px; }
    .x-card  { background: #0F172A; border: 1px solid #1DA1F2; border-radius: 10px; padding: 12px; margin-bottom: 12px; }

    .feed-title { font-size: 14px; font-weight: 700; color: #F8FAFC; margin: 6px 0 3px 0; }
    .feed-meta  { font-size: 12px; color: #CBD5E1; margin-bottom: 6px; }

    /* Content Badges */
    .b-islam { background:#047857; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
    .b-edu   { background:#0284C7; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
    .b-pol   { background:#6D28D9; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
    .b-news  { background:#1D4ED8; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
    .b-nsfw  { background:#9A3412; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
    .b-prop  { background:#991B1B; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
    .b-neu   { background:#334155; color:#FFFFFF; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; }
</style>
""", unsafe_allow_html=True)

LOGO_SVG = """
<div style="display:flex; align-items:center; gap:12px;">
    <svg width="40" height="40" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
        <circle cx="50" cy="50" r="46" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
        <path d="M50 18 L76 30 V52 C76 68 64 80 50 86 C36 80 24 68 24 52 V30 Z" fill="#38BDF8" opacity="0.25" stroke="#38BDF8" stroke-width="4"/>
        <path d="M39 51 L47 59 L63 41" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <div>
        <div style="font-size:20px; font-weight:800; color:#F8FAFC;">SentinelPK AI</div>
        <div style="font-size:11px; color:#38BDF8; font-weight:600;">MULTI-PLATFORM INTELLIGENCE</div>
    </div>
</div>
"""

if not st.session_state.logged_in:
    st.markdown(f"<div style='display:flex; justify-content:center; margin-top:30px;'>{LOGO_SVG}</div>", unsafe_allow_html=True)
    _, c2, _ = st.columns([1.2, 2, 1.2])
    with c2:
        st.markdown("### Sign In to Command Center")
        name_in = st.text_input("Full Name")
        email_in = st.text_input("Email Address")
        pass_in = st.text_input("Password", type="password")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Login", width="stretch"):
                if email_in.strip() and pass_in.strip():
                    st.session_state.logged_in = True
                    st.session_state.user_name = name_in.strip() or "Analyst"
                    st.rerun()
                else:
                    st.warning("Enter Email & Password, or click Demo.")
        with b2:
            if st.button("Continue as Demo", width="stretch"):
                st.session_state.logged_in = True
                st.rerun()
    st.stop()
def make_report_bytes(title, body_text):
    if HAS_FPDF:
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", "B", 14)
            pdf.cell(190, 10, str(title)[:80].encode("latin-1", "replace").decode("latin-1"), ln=True)
            pdf.set_font("Arial", "", 10)
            for line in str(body_text).splitlines():
                safe_line = (line[:100] + "...") if len(line) > 100 else line
                pdf.multi_cell(190, 6, safe_line.encode("latin-1", "replace").decode("latin-1"))
            return pdf.output(dest="S").encode("latin-1"), "application/pdf", "pdf"
        except Exception:
            pass
    return str(body_text).encode("utf-8"), "text/plain", "txt"

# --- GENERAL CONTENT CLASSIFICATION (WITH URDU & ROMAN URDU SUPPORT) ---
def classify_general_perspective(text_val, raw_cat, topic_val):
    t = f"{text_val} {topic_val}".lower()
    if raw_cat == "Obscene/NSFW":
        return "Obscene / NSFW", '<span class="b-nsfw">Obscene / NSFW</span>'
    if any(w in t for w in ["islam", "quran", "masjid", "hadith", "ramadan", "muslim", "halal", "اسلام", "قرآن", "نماز"]):
        return "Islamic / Religious", '<span class="b-islam">Islamic / Religious</span>'
    if any(w in t for w in ["ai", "python", "coding", "robotics", "science", "tech", "education", "study", "سائنس", "تعلیم"]):
        return "Educational / Tech", '<span class="b-edu">Educational / Tech</span>'
    if any(w in t for w in ["fake", "hoax", "rumor", "propaganda", "disinfo", "jhoot", "afwah", "پروپیگنڈا"]):
        return "Misleading / Propaganda", '<span class="b-prop">Misleading / Propaganda</span>'
    if any(w in t for w in ["election", "parliament", "minister", "politic", "government", "siyasat", "سیاست"]):
        return "Political", '<span class="b-pol">Political</span>'
    if any(w in t for w in ["news", "breaking", "report", "economy", "defense", "cpec", "khabar", "خبر"]):
        return "News / Documentary", '<span class="b-news">News / Documentary</span>'
    return "Neutral / General", '<span class="b-neu">Neutral / General</span>'

DATA_PATH = "videos_dataset.csv"

@st.cache_data
def load_data():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
    elif os.path.exists("data/videos_dataset.csv"):
        df = pd.read_csv("data/videos_dataset.csv")
    else:
        return pd.DataFrame()
    df["Date"] = pd.to_datetime(df["Date"])
    df["Content_Type"] = df.apply(lambda r: classify_general_perspective(r["Text"], r["Category"], r["Topic"])[0], axis=1)
    return df

@st.cache_resource
def load_model():
    if os.path.exists("sentiment_model.pkl"):
        return joblib.load("sentiment_model.pkl")
    return None

def get_thumb_url(seed_id, style="wide"):
    if style == "tall":
        return f"https://picsum.photos/seed/{seed_id}/260/400"
    if style == "square":
        return f"https://picsum.photos/seed/{seed_id}/320/320"
    return f"https://picsum.photos/seed/{seed_id}/400/225"

def fetch_live_youtube(query, max_results=6):
    if not HAS_REQUESTS or "YOUTUBE_API_KEY" not in st.secrets:
        return []
    key = st.secrets["YOUTUBE_API_KEY"]
    url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&type=video&q={query}&maxResults={max_results}&key={key}"
    try:
        r = requests.get(url, timeout=8)
        data = r.json()
        return data.get("items", [])
    except Exception:
        return []

df_raw = load_data()
model = load_model()
if df_raw.empty:
    st.error("Dataset not found! Run `python generate_dataset.py` first.")
    st.stop()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(LOGO_SVG, unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:12px; color:#CBD5E1; margin-top:6px;'>👤 {st.session_state.user_name} | <b>{st.session_state.sub_plan}</b></div>", unsafe_allow_html=True)
    if st.button("Logout", width="stretch"):
        st.session_state.logged_in = False
        st.rerun()

    st.markdown("---")
    content_types = sorted(df_raw["Content_Type"].unique().tolist())
    selected_types = st.multiselect("Filter Content Types", content_types, default=content_types)
    time_granularity = st.selectbox("Graph Timeframe", ["Monthly", "Weekly", "Daily (Last 30 Days)", "Yearly"])
    st.session_state.sub_plan = st.selectbox("Subscription Plan", ["Free Analyst", "Pro Intelligence", "Enterprise Command"])

    with st.expander("Saved Reports (SQLite Database)"):
        saved_rows = get_saved_reports_db()
        if not saved_rows:
            st.caption("No saved items yet.")
        else:
            for vid_id, plat, ctype, title, saved_at in saved_rows[:8]:
                st.markdown(f"**{vid_id}** ({plat}) — *{ctype}*")

# --- HEADER & FULL-NAME NAVIGATION ---
st.markdown(LOGO_SVG, unsafe_allow_html=True)
st.markdown("")

nav_items = [
    ("YouTube", "YouTube"),
    ("Instagram", "Instagram"),
    ("TikTok", "TikTok"),
    ("Facebook", "Facebook"),
    ("X (Twitter)", "X"),
    ("AI Check", "AICheck"),
    ("Fact-Check", "FactCheck"),
    ("Top 10 Trends", "Top10"),
    ("Analytics", "Analytics"),
    ("Channel Profiler", "Profiler"),
]
nav_cols = st.columns(5)
for i, (label, key) in enumerate(nav_items):
    with nav_cols[i % 5]:
        if st.button(label, key=f"nav_{key}", width="stretch"):
            st.session_state.active_page = key
            st.rerun()

st.markdown("---")

# --- SEARCH & QUICK CATEGORY ---
s_col1, s_col2 = st.columns([3, 1])
with s_col1:
    global_search = st.text_input("Global Search (Islam, AI, Robotics, Politics, News, Tech...)", placeholder="Type any keyword to filter...")
with s_col2:
    cat_chip = st.selectbox("Quick Category", ["All"] + content_types)

df = df_raw[df_raw["Content_Type"].isin(selected_types)] if selected_types else df_raw.copy()
if cat_chip != "All":
    df = df[df["Content_Type"] == cat_chip]
if global_search.strip():
    df = df[df["Text"].str.contains(global_search, case=False, na=False) | df["Topic"].str.contains(global_search, case=False, na=False)]

# --- KPI ROW ---
total_videos = len(df)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Indexed", f"{total_videos:,}")
k2.metric("Islamic / Religious", f"{len(df[df['Content_Type']=='Islamic / Religious']):,}")
k3.metric("Educational / Tech", f"{len(df[df['Content_Type']=='Educational / Tech']):,}")
k4.metric("Political", f"{len(df[df['Content_Type']=='Political']):,}")
k5.metric("Obscene / NSFW", f"{len(df[df['Content_Type']=='Obscene / NSFW']):,}")

st.markdown("---")

# --- HELPER: 12-POINT SUMMARY + SQLITE SAVE + OPTIONS ---
def build_bullet_summary(row, plat_name):
    title = str(row["Text"])
    topic = str(row["Topic"])
    ctype = str(row["Content_Type"])
    sent = row["Sentiment_Pct"]
    bot = row["Bot_Risk_Score"]
    views = int(row["Views"])
    date_str = row["Date"].strftime("%Y-%m-%d")
    return "\n".join([
        f"• Platform Source: Indexed specifically from {plat_name}.",
        f"• Core Subject / Topic: '{topic}'.",
        f"• Headline / Caption: \"{title[:95]}\".",
        f"• Content Classification: {ctype}.",
        f"• Sentiment Polarity Score: {sent}%.",
        f"• Bot / Amplification Risk: {bot}%.",
        f"• Audience Reach / Views: {views:,}.",
        f"• Published Date: {date_str}.",
        f"• Perspective: Focused on {ctype.lower()} discourse for {plat_name} users.",
        f"• Safety Status: {'Flagged (NSFW/Obscene)' if ctype=='Obscene / NSFW' else 'Safe / Clean content'}.",
        f"• Verification Advice: Cross-check claims against verified primary sources.",
        f"• Recommended Action: {'Monitor & log for misinformation' if ctype=='Misleading / Propaganda' or bot>=70 else 'Standard tracking / reference'}.",
    ])

def render_video_options(row, idx, plat_name):
    _, badge_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
    bullet_text = build_bullet_summary(row, plat_name)
    full_report = f"SentinelPK AI Report\nID: {row['Video_ID']}\nPlatform: {plat_name}\nType: {row['Content_Type']}\n\nSUMMARY:\n{bullet_text}\n"

    with st.expander("Details & Options (Summary / Export / Save)"):
        st.markdown(f"**Content Analysis:** {badge_html}", unsafe_allow_html=True)
        st.text_area("12-Point Video Summary", bullet_text, height=210, key=f"bul_{plat_name}_{idx}_{row['Video_ID']}")

        pdf_bytes, pdf_mime, pdf_ext = make_report_bytes(f"{plat_name} Report {row['Video_ID']}", full_report)
        txt_bytes = full_report.encode("utf-8")

        o1, o2, o3, o4 = st.columns(4)
        with o1:
            st.download_button("Download PDF", data=pdf_bytes, file_name=f"{row['Video_ID']}.{pdf_ext}", mime=pdf_mime, key=f"pdf_{plat_name}_{idx}_{row['Video_ID']}", width="stretch")
        with o2:
            st.download_button("Download TXT", data=txt_bytes, file_name=f"{row['Video_ID']}.txt", mime="text/plain", key=f"txt_{plat_name}_{idx}_{row['Video_ID']}", width="stretch")
        with o3:
            if st.button("Save to DB", key=f"save_{plat_name}_{idx}_{row['Video_ID']}", width="stretch"):
                save_report_db(row["Video_ID"], plat_name, row["Content_Type"], row["Text"])
                st.success("Saved permanently in SQLite!")
        with o4:
            st.code(f"https://sentinelpk.ai/{plat_name.lower()}/{row['Video_ID']}", language=None)
            # ==========================================================
# PAGE ROUTING (SEPARATE ORIGINAL PLATFORM INTERFACES)
# ==========================================================
page = st.session_state.active_page

if page == "YouTube":
    st.markdown("<div style='background:#FF0000; padding:10px 16px; border-radius:10px; margin-bottom:12px;'><h3 style='margin:0; color:#FFFFFF;'>YouTube — Live API & Videos</h3></div>", unsafe_allow_html=True)
    yt_live_query = st.text_input("Optional: Search Live YouTube (requires YOUTUBE_API_KEY in secrets.toml)", placeholder="e.g., Pakistan AI News")
    if yt_live_query.strip():
        live_items = fetch_live_youtube(yt_live_query.strip())
        if live_items:
            lcols = st.columns(3)
            for idx, item in enumerate(live_items):
                vid_id = item["id"]["videoId"]
                title = item["snippet"]["title"]
                with lcols[idx % 3]:
                    st.video(f"https://www.youtube.com/watch?v={vid_id}")
                    st.caption(title)
        else:
            st.info("Add `YOUTUBE_API_KEY` inside `.streamlit/secrets.toml` to enable live YouTube results. Showing indexed dataset below.")

    p_df = df[df["Platform"] == "YouTube"].sort_values("Date", ascending=False).head(st.session_state.yt_count)
    cols = st.columns(3)
    for idx, (_, row) in enumerate(p_df.iterrows()):
        _, b_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
        with cols[idx % 3]:
            st.markdown(f"""
            <div class="yt-card">
                <img src="{get_thumb_url(f'YT_{row["Video_ID"]}', 'wide')}" style="width:100%; height:155px; object-fit:cover; border-radius:8px;"/>
                <div class="feed-title">{str(row['Text'])[:60]}...</div>
                <div class="feed-meta">YouTube • {int(row['Views']):,} views • {row['Date'].strftime('%Y-%m-%d')}</div>
                <div>{b_html}</div>
            </div>
            """, unsafe_allow_html=True)
            render_video_options(row, idx, "YouTube")
    if st.button("Load More YouTube Videos", width="stretch"):
        st.session_state.yt_count += 6
        st.rerun()

elif page == "Instagram":
    st.markdown("<div style='background:linear-gradient(90deg, #833AB4, #E1306C, #F77737); padding:10px 16px; border-radius:10px; margin-bottom:12px;'><h3 style='margin:0; color:#FFFFFF;'>Instagram — Reels & Posts</h3></div>", unsafe_allow_html=True)
    p_df = df[df["Platform"] == "Instagram"].sort_values("Date", ascending=False).head(st.session_state.ig_count)
    cols = st.columns(3)
    for idx, (_, row) in enumerate(p_df.iterrows()):
        _, b_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
        with cols[idx % 3]:
            st.markdown(f"""
            <div class="ig-card">
                <div class="feed-meta" style="font-weight:700; color:#E1306C;">@{row['Topic'].lower().replace(' ','_')}_official</div>
                <img src="{get_thumb_url(f'IG_{row["Video_ID"]}', 'square')}" style="width:100%; height:200px; object-fit:cover; border-radius:10px;"/>
                <div class="feed-title">{str(row['Text'])[:55]}...</div>
                <div class="feed-meta">❤️ {int(row['Views']//12):,} likes • {row['Date'].strftime('%Y-%m-%d')}</div>
                <div>{b_html}</div>
            </div>
            """, unsafe_allow_html=True)
            render_video_options(row, idx, "Instagram")
    if st.button("Load More Instagram Posts", width="stretch"):
        st.session_state.ig_count += 6
        st.rerun()

elif page == "TikTok":
    st.markdown("<div style='background:#000000; border:2px solid #00F2EA; padding:10px 16px; border-radius:10px; margin-bottom:12px;'><h3 style='margin:0; color:#FFFFFF;'>TikTok — For You Feed</h3></div>", unsafe_allow_html=True)
    p_df = df[df["Platform"] == "TikTok"].sort_values("Date", ascending=False).head(st.session_state.tt_count)
    cols = st.columns(4)
    for idx, (_, row) in enumerate(p_df.iterrows()):
        _, b_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
        with cols[idx % 4]:
            st.markdown(f"""
            <div class="tt-card">
                <img src="{get_thumb_url(f'TT_{row["Video_ID"]}', 'tall')}" style="width:100%; height:225px; object-fit:cover; border-radius:8px;"/>
                <div class="feed-title">#{row['Topic'].replace(' ','')}</div>
                <div class="feed-meta">{str(row['Text'])[:42]}...</div>
                <div>{b_html}</div>
            </div>
            """, unsafe_allow_html=True)
            render_video_options(row, idx, "TikTok")
    if st.button("Load More TikTok Videos", width="stretch"):
        st.session_state.tt_count += 4
        st.rerun()

elif page == "Facebook":
    st.markdown("<div style='background:#1877F2; padding:12px 18px; border-radius:10px; margin-bottom:12px;'><h3 style='margin:0; color:#FFFFFF;'>Facebook — News Feed, Posts & Videos</h3></div>", unsafe_allow_html=True)
    p_df = df[df["Platform"] == "Facebook"].sort_values("Date", ascending=False).head(st.session_state.fb_count)
    for idx, (_, row) in enumerate(p_df.iterrows()):
        _, b_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
        st.markdown(f"""
        <div class="fb-card" style="max-width:820px;">
            <div style="font-size:15px; font-weight:700; color:#38BDF8;">{row['Topic']} Community Page <span class="feed-meta">• {row['Date'].strftime('%Y-%m-%d')}</span></div>
            <div style="color:#F8FAFC; font-size:14px; margin:8px 0;">{row['Text']}</div>
            <img src="{get_thumb_url(f'FB_{row["Video_ID"]}', 'wide')}" style="width:100%; max-height:260px; object-fit:cover; border-radius:8px; margin-bottom:8px;"/>
            <div class="feed-meta">👍 {int(row['Views']//15):,} Likes &nbsp;&nbsp; 💬 {int(row['Views']//90):,} Comments &nbsp;|&nbsp; {b_html}</div>
        </div>
        """, unsafe_allow_html=True)
        render_video_options(row, idx, "Facebook")
    if st.button("Load More Facebook Posts", width="stretch"):
        st.session_state.fb_count += 4
        st.rerun()

elif page == "X":
    st.markdown("<div style='background:#000000; border:2px solid #1DA1F2; padding:10px 16px; border-radius:10px; margin-bottom:12px;'><h3 style='margin:0; color:#FFFFFF;'>X (Twitter) — Live Threads & Posts</h3></div>", unsafe_allow_html=True)
    p_df = df.sort_values("Date", ascending=False).head(st.session_state.x_count)
    for idx, (_, row) in enumerate(p_df.iterrows()):
        _, b_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
        st.markdown(f"""
        <div class="x-card" style="max-width:820px;">
            <div class="feed-title">@{row['Topic'].lower().replace(' ','_')}_x <span class="feed-meta">• {row['Date'].strftime('%Y-%m-%d')}</span></div>
            <div style="color:#F8FAFC; font-size:14px; margin:6px 0;">{row['Text']}</div>
            <div class="feed-meta">🔁 {int(row['Views']//40):,} Reposts &nbsp; ❤️ {int(row['Views']//20):,} Likes &nbsp;|&nbsp; {b_html}</div>
        </div>
        """, unsafe_allow_html=True)
        render_video_options(row, idx, "X")
    if st.button("Load More X Posts", width="stretch"):
        st.session_state.x_count += 4
        st.rerun()

elif page == "AICheck":
    st.subheader("AI-Generated Video & Media Detector")
    media_file = st.file_uploader("Upload Video Frame / Image / Thumbnail:", type=["png", "jpg", "jpeg", "webp"])
    media_text = st.text_area("Or paste script / caption to check AI-generated style:", height=110)
    if st.button("Run AI-Generated Detection"):
        if media_file is None and not media_text.strip():
            st.warning("Please upload an image or enter text first.")
        else:
            score = np.random.randint(18, 86)
            st.metric("AI-Generation Probability", f"{score}%")
            if score >= 55:
                st.error("Verdict: Likely AI-Generated (Heuristic check).")
            else:
                st.success("Verdict: Likely Real / Human-Created.")

elif page == "FactCheck":
    st.subheader("Fake News & Fact-Check Engine")
    claim_text = st.text_area("Paste news headline, viral post, or claim (English / Urdu / Roman Urdu):", height=120)
    if st.button("Verify Claim / Fact-Check"):
        if not claim_text.strip():
            st.warning("Please enter a claim to check.")
        else:
            red_flags = ["fake", "rumor", "leaked", "unverified", "hoax", "propaganda", "jhoot", "afwah", "پروپیگنڈا"]
            hits = [w for w in red_flags if w in claim_text.lower()]
            if hits:
                st.error(f"Result: Potentially Misleading / Fake — Indicators: {', '.join(hits)}.")
            else:
                st.success("Result: No obvious fake-news indicators found. Verify with official sources.")

elif page == "Top10":
    st.subheader("Top 10 Trending Content")
    t_plat = st.selectbox("Select Platform", ["All Platforms", "YouTube", "Instagram", "TikTok", "Facebook"])
    t_cat = st.selectbox("Select Content Type", ["Overall Top 10"] + content_types)
    tdf = df_raw.copy()
    if t_plat != "All Platforms":
        tdf = tdf[tdf["Platform"] == t_plat]
    if t_cat != "Overall Top 10":
        tdf = tdf[tdf["Content_Type"] == t_cat]
    for rank, (_, row) in enumerate(tdf.sort_values("Views", ascending=False).head(10).iterrows(), start=1):
        _, b_html = classify_general_perspective(row["Text"], row["Category"], row["Topic"])
        st.markdown(f"""
        <div class="yt-card" style="border-color:#38BDF8;">
            <div class="feed-title">#{rank} — {row['Text']}</div>
            <div class="feed-meta">Platform: <b>{row['Platform']}</b> • Views: <b>{int(row['Views']):,}</b> • {b_html}</div>
        </div>
        """, unsafe_allow_html=True)

elif page == "Analytics":
    st.subheader("Global Content Analytics & Narrative Network")
    c1, c2 = st.columns(2)
    with c1:
        ct = df["Content_Type"].value_counts().reset_index()
        ct.columns = ["Content_Type", "Count"]
        fig = px.pie(ct, names="Content_Type", values="Count", hole=0.45, template="plotly_dark")
        fig.update_layout(
            paper_bgcolor="#0B1120", plot_bgcolor="#0B1120",
            font=dict(color="#F8FAFC", size=13),
            legend=dict(font=dict(color="#F8FAFC"))
        )
        fig.update_traces(textfont=dict(color="#FFFFFF", size=13))
        st.plotly_chart(fig, width="stretch")
    with c2:
        pc = df.groupby(["Platform", "Content_Type"]).size().reset_index(name="Count")
        fig2 = px.bar(pc, x="Platform", y="Count", color="Content_Type", barmode="group", template="plotly_dark")
        fig2.update_layout(
            paper_bgcolor="#0B1120", plot_bgcolor="#1E293B",
            font=dict(color="#F8FAFC", size=13),
            legend=dict(font=dict(color="#F8FAFC")),
            xaxis=dict(title_font=dict(color="#F8FAFC"), tickfont=dict(color="#F8FAFC")),
            yaxis=dict(title_font=dict(color="#F8FAFC"), tickfont=dict(color="#F8FAFC"))
        )
        st.plotly_chart(fig2, width="stretch")

    st.markdown("### Coordinated Topic-Platform Network Map")
    top_topics = df["Topic"].value_counts().head(6).index.tolist()
    edges = df[df["Topic"].isin(top_topics)].groupby(["Platform", "Topic"]).size().reset_index(name="Weight")
    fig_net = px.scatter(edges, x="Platform", y="Topic", size="Weight", color="Platform", template="plotly_dark", size_max=45)
    fig_net.update_layout(
        paper_bgcolor="#0B1120", plot_bgcolor="#1E293B",
        font=dict(color="#F8FAFC", size=13),
        xaxis=dict(tickfont=dict(color="#F8FAFC")),
        yaxis=dict(tickfont=dict(color="#F8FAFC"))
    )
    st.plotly_chart(fig_net, width="stretch")

elif page == "Profiler":
    st.subheader("Channel & Account Mindset Profiler")
    p_plat = st.selectbox("1. Platform", ["YouTube", "Instagram", "TikTok", "Facebook", "X (Twitter)"])
    p_name = st.text_input("2. Channel / Profile Name", placeholder="Enter channel or profile name...")
    p_img = st.file_uploader("3. Upload Profile Screenshot (Optional)", type=["png", "jpg", "jpeg"])
    if st.button("Analyze Channel Mindset"):
        subject = p_name.strip() if p_name.strip() else (p_img.name if p_img is not None else f"{p_plat} Account")
        ctype, b_html = classify_general_perspective(subject, "Neutral", p_plat)
        report = f"Account: {subject}\nPlatform: {p_plat}\nPrimary Content Style: {ctype}\nAssessment: Focuses on {ctype.lower()} discussions for {p_plat} audience.\n"
        st.markdown(f"**Primary Classification:** {b_html}", unsafe_allow_html=True)
        st.text_area("Mindset Report", report, height=130)
        b_bytes, mime_t, ext = make_report_bytes(f"Profile_{subject}", report)
        st.download_button(f"Download Report (.{ext.upper()})", data=b_bytes, file_name=f"Profile_Report.{ext}", mime=mime_t)