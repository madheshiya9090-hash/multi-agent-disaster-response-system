import json
import math
import sqlite3
from datetime import datetime
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "disaster_response.db"
COORD_LOG_PATH = BASE_DIR / "coordination_log.json"

st.set_page_config(
    page_title="Multi-Agent Disaster Response System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Dark Navy Blue (#0B1220) Base Background */
    .stApp {
        background-color: #0B1220 !important;
        background-image:
            radial-gradient(circle at 12% 10%, rgba(6, 182, 212, 0.14), transparent 42%),
            radial-gradient(circle at 88% 12%, rgba(2, 132, 199, 0.12), transparent 40%),
            radial-gradient(rgba(203, 213, 225, 0.06) 1px, transparent 1px) !important;
        background-size: 100% 100%, 100% 100%, 24px 24px !important;
        color: #FFFFFF !important;
        border-radius: 12px;
    }

    /* Sidebar in Dark Navy Blue (#0B1220) with 12px Corners */
    [data-testid="stSidebar"] {
        background-color: #0B1220 !important;
        background-image: linear-gradient(180deg, #0B1220 0%, #070C16 100%) !important;
        border-right: 1px solid rgba(148, 163, 184, 0.25) !important;
    }
    .cmd-logo-box {
        background: #111B2E;
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-left: 4px solid #06B6D4;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .cmd-logo-box:hover {
        transform: translateY(-2px);
        border-color: #22D3EE;
        box-shadow: 0 8px 20px rgba(6, 182, 212, 0.18);
    }
    .static-meta-box {
        background: #111B2E;
        border: 1px solid rgba(148, 163, 184, 0.28);
        border-radius: 12px;
        padding: 11px 13px;
        margin-top: 12px;
        transition: border-color 0.2s ease;
    }
    .static-meta-box:hover {
        border-color: #64748B;
    }

    /* Menu Radio Items: 12px Radius, White/Light Grey Text, Smooth Hover, Blue-Cyan Active Gradient */
    [data-testid="stSidebar"] div[role="radiogroup"] {
        display: flex !important;
        flex-direction: column !important;
        gap: 7px !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: #111B2E !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 12px !important;
        padding: 9px 13px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1),
                    background 0.22s ease,
                    border-color 0.22s ease,
                    box-shadow 0.22s ease !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label *,
    [data-testid="stSidebar"] div[role="radiogroup"] > label p,
    [data-testid="stSidebar"] div[role="radiogroup"] > label span,
    [data-testid="stSidebar"] div[role="radiogroup"] > label div {
        color: #CBD5E1 !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
        opacity: 1 !important;
        transition: color 0.18s ease !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: #16243D !important;
        border-color: #38BDF8 !important;
        transform: translateX(4px) !important;
        box-shadow: 0 4px 14px rgba(6, 182, 212, 0.16) !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover * {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(135deg, #0284C7 0%, #06B6D4 100%) !important;
        border: 1px solid #67E8F9 !important;
        border-radius: 12px !important;
        box-shadow: 0 6px 18px rgba(6, 182, 212, 0.35) !important;
        transform: translateX(3px) !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) * {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    /* Button Click & Smooth Hover Animation (12px Corners) */
    @keyframes cmdBtnClick {
        0% {
            transform: scale(0.95);
            box-shadow: 0 0 0 0 rgba(6, 182, 212, 0.75);
        }
        65% {
            transform: scale(1.01);
            box-shadow: 0 0 0 10px rgba(6, 182, 212, 0);
        }
        100% {
            transform: scale(1);
            box-shadow: 0 4px 14px rgba(2, 132, 199, 0.32);
        }
    }

    div.stButton > button, div.stDownloadButton > button {
        position: relative !important;
        overflow: hidden !important;
        background: linear-gradient(135deg, #0284C7 0%, #06B6D4 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #38BDF8 !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 0.42rem 0.75rem !important;
        width: 100%;
        transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1),
                    box-shadow 0.22s ease,
                    filter 0.2s ease !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        filter: brightness(1.08) !important;
        border-color: #A5F3FC !important;
        box-shadow: 0 8px 20px rgba(6, 182, 212, 0.36) !important;
        color: #FFFFFF !important;
    }
    div.stButton > button:active,
    div.stDownloadButton > button:active,
    div.stButton > button.cmd-clicked,
    div.stDownloadButton > button.cmd-clicked {
        animation: cmdBtnClick 0.32s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }

    label, .stMarkdown p, .stSelectbox label, .stTextInput label,
    .stTextArea label, .stSlider label, .stNumberInput label, .stMultiSelect label {
        color: #CBD5E1 !important;
    }
    input, textarea, select {
        background-color: #111B2E !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(148, 163, 184, 0.35) !important;
        border-radius: 12px !important;
    }

    /* Header Bar (12px Corners) */
    .eoc-top-bar {
        background: #111B2E;
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 12px;
        padding: 12px 18px;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .eoc-top-bar:hover {
        border-color: #22D3EE;
        box-shadow: 0 6px 20px rgba(6, 182, 212, 0.14);
    }

    /* Live SOS Banner & Call Box */
    @keyframes sosPulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.55); }
        50% { box-shadow: 0 0 22px 4px rgba(239, 68, 68, 0.25); }
    }
    .sos-active-banner {
        background: linear-gradient(90deg, rgba(127, 29, 29, 0.94), rgba(153, 27, 27, 0.88), rgba(127, 29, 29, 0.94));
        border: 1.5px solid #F87171;
        border-radius: 12px;
        padding: 10px 16px;
        margin-bottom: 10px;
        animation: sosPulse 1.8s infinite;
    }
    .sos-standby-banner {
        background: #111B2E;
        border: 1px solid rgba(148, 163, 184, 0.3);
        border-radius: 12px;
        padding: 9px 14px;
        margin-bottom: 10px;
    }
    .sos-call-card {
        background: linear-gradient(145deg, rgba(19, 36, 63, 0.96), #0B1220);
        border: 1px solid #38BDF8;
        border-radius: 12px;
        padding: 10px 14px;
        margin-bottom: 12px;
    }
    .sos-call-live {
        background: linear-gradient(145deg, rgba(15, 62, 52, 0.95), #0B1220);
        border: 1.5px solid #34D399;
        border-radius: 12px;
        padding: 10px 14px;
        margin-bottom: 12px;
        box-shadow: 0 0 18px rgba(16, 185, 129, 0.25);
    }

    /* Separate Colour Themes + 12px Rounded Corners + Smooth Hover */
    .kpi-crimson {
        background: linear-gradient(160deg, rgba(69, 14, 30, 0.92), #0B1220);
        border: 1px solid #F43F5E;
        border-top: 3px solid #FB7185;
        border-radius: 12px;
        padding: 12px 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-crimson:hover { transform: translateY(-2px); box-shadow: 0 8px 18px rgba(244, 63, 94, 0.22); }

    .kpi-cyan {
        background: linear-gradient(160deg, rgba(8, 47, 73, 0.92), #0B1220);
        border: 1px solid #06B6D4;
        border-top: 3px solid #22D3EE;
        border-radius: 12px;
        padding: 12px 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-cyan:hover { transform: translateY(-2px); box-shadow: 0 8px 18px rgba(6, 182, 212, 0.24); }

    .kpi-emerald {
        background: linear-gradient(160deg, rgba(6, 56, 44, 0.92), #0B1220);
        border: 1px solid #10B981;
        border-top: 3px solid #34D399;
        border-radius: 12px;
        padding: 12px 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-emerald:hover { transform: translateY(-2px); box-shadow: 0 8px 18px rgba(16, 185, 129, 0.22); }

    .kpi-violet {
        background: linear-gradient(160deg, rgba(49, 16, 82, 0.92), #0B1220);
        border: 1px solid #A855F7;
        border-top: 3px solid #C084FC;
        border-radius: 12px;
        padding: 12px 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-violet:hover { transform: translateY(-2px); box-shadow: 0 8px 18px rgba(168, 85, 247, 0.22); }

    .sec-map {
        background: linear-gradient(165deg, rgba(11, 27, 48, 0.95), #0B1220);
        border: 1px solid #22D3EE;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sec-feed {
        background: linear-gradient(165deg, rgba(58, 25, 11, 0.94), #0B1220);
        border: 1px solid #FB923C;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sec-agents {
        background: linear-gradient(165deg, rgba(9, 46, 44, 0.94), #0B1220);
        border: 1px solid #2DD4BF;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sec-msg {
        background: linear-gradient(165deg, rgba(16, 36, 66, 0.95), #0B1220);
        border: 1px solid #38BDF8;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sec-stats {
        background: linear-gradient(165deg, rgba(15, 33, 68, 0.94), #0B1220);
        border: 1px solid #60A5FA;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sec-alloc {
        background: linear-gradient(165deg, rgba(60, 40, 9, 0.94), #0B1220);
        border: 1px solid #FBBF24;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sec-timeline {
        background: linear-gradient(165deg, rgba(46, 17, 65, 0.94), #0B1220);
        border: 1px solid #C084FC;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }

    .feed-row {
        background: rgba(17, 27, 46, 0.9);
        border: 1px solid rgba(251, 146, 60, 0.32);
        border-radius: 12px;
        padding: 8px 10px;
        margin-bottom: 8px;
        transition: transform 0.16s ease, border-color 0.16s ease;
    }
    .feed-row:hover { transform: translateX(2px); border-color: #FB923C; }

    .msg-bubble {
        background: rgba(17, 27, 46, 0.92);
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-left: 3px solid #38BDF8;
        border-radius: 12px;
        padding: 8px 11px;
        margin-bottom: 7px;
        font-size: 0.8rem;
    }
    .msg-bubble-sos {
        background: rgba(69, 14, 24, 0.72);
        border: 1px solid rgba(248, 113, 113, 0.5);
        border-left: 3px solid #EF4444;
        border-radius: 12px;
        padding: 8px 11px;
        margin-bottom: 7px;
        font-size: 0.8rem;
    }

    .veh-chip-box {
        background: rgba(17, 27, 46, 0.92);
        border: 1px solid #22D3EE;
        border-radius: 12px;
        padding: 7px 9px;
        margin-top: 6px;
        font-size: 0.78rem;
        transition: transform 0.16s ease, box-shadow 0.16s ease;
    }
    .veh-chip-box:hover { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(34, 211, 238, 0.2); }

    .slogan-box {
        background: linear-gradient(135deg, #0284C7 0%, #06B6D4 100%);
        border: 1px solid #A5F3FC;
        border-radius: 12px;
        padding: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def inject_click_sound_and_anim():
    components.html("""
    <script>
    (function() {
        const w = window.parent || window;
        if (w.__eocSoundAnimAttached) return;
        w.__eocSoundAnimAttached = true;

        let audioCtx = null;
        function playClickSound() {
            try {
                const AudioCls = w.AudioContext || w.webkitAudioContext;
                if (!AudioCls) return;
                if (!audioCtx) audioCtx = new AudioCls();
                if (audioCtx.state === 'suspended') audioCtx.resume();

                const t = audioCtx.currentTime;
                const osc = audioCtx.createOscillator();
                const gain = audioCtx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(840, t);
                osc.frequency.exponentialRampToValueAtTime(340, t + 0.055);

                gain.gain.setValueAtTime(0.16, t);
                gain.gain.exponentialRampToValueAtTime(0.001, t + 0.06);

                osc.connect(gain);
                gain.connect(audioCtx.destination);
                osc.start(t);
                osc.stop(t + 0.065);
            } catch (e) {}
        }

        w.document.addEventListener('pointerdown', function(ev) {
            const btn = ev.target && ev.target.closest('button, [role="radio"]');
            if (!btn) return;
            playClickSound();
            if (btn.tagName === 'BUTTON') {
                btn.classList.remove('cmd-clicked');
                void btn.offsetWidth;
                btn.classList.add('cmd-clicked');
                setTimeout(() => btn.classList.remove('cmd-clicked'), 340);
            }
        }, true);
    })();
    </script>
    """, height=0)


inject_click_sound_and_anim()


def play_live_alert_sound(mode="sos", nonce=0):
    if st.session_state.get("alert_muted", False):
        return
    components.html(f"""
    <script>
    (function() {{
        const w = window.parent || window;
        const mode = "{mode}";
        const nonce = "{nonce}";
        try {{
            const AudioCls = w.AudioContext || w.webkitAudioContext;
            if (!AudioCls) return;
            const ctx = new AudioCls();
            if (ctx.state === 'suspended') ctx.resume();
            const now = ctx.currentTime;

            function tone(freq, startOffset, dur, waveType, peakGain) {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = waveType || 'sawtooth';
                osc.frequency.setValueAtTime(freq, now + startOffset);
                gain.gain.setValueAtTime(peakGain || 0.16, now + startOffset);
                gain.gain.exponentialRampToValueAtTime(0.001, now + startOffset + dur);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(now + startOffset);
                osc.stop(now + startOffset + dur + 0.02);
            }}

            function sirenSweep(startFreq, endFreq, startOffset, dur, peakGain) {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(startFreq, now + startOffset);
                osc.frequency.linearRampToValueAtTime(endFreq, now + startOffset + dur * 0.55);
                osc.frequency.linearRampToValueAtTime(startFreq, now + startOffset + dur);
                gain.gain.setValueAtTime(0.001, now + startOffset);
                gain.gain.linearRampToValueAtTime(peakGain || 0.22, now + startOffset + 0.04);
                gain.gain.exponentialRampToValueAtTime(0.001, now + startOffset + dur);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(now + startOffset);
                osc.stop(now + startOffset + dur + 0.03);
            }}

            if (mode === "red_alert_siren") {{
                sirenSweep(580, 1080, 0.00, 0.45, 0.22);
                sirenSweep(580, 1080, 0.46, 0.45, 0.22);
                sirenSweep(580, 1080, 0.92, 0.45, 0.22);
            }} else if (mode === "sos") {{
                tone(960, 0.00, 0.18, 'sawtooth', 0.18);
                tone(640, 0.18, 0.18, 'sawtooth', 0.18);
                tone(960, 0.38, 0.18, 'sawtooth', 0.18);
                tone(640, 0.56, 0.22, 'sawtooth', 0.18);
            }} else if (mode === "warning") {{
                tone(740, 0.00, 0.14, 'square', 0.13);
                tone(554, 0.15, 0.14, 'square', 0.13);
                tone(740, 0.33, 0.14, 'square', 0.13);
                tone(554, 0.48, 0.16, 'square', 0.13);
            }} else if (mode === "incident") {{
                tone(784, 0.00, 0.12, 'triangle', 0.18);
                tone(1046, 0.13, 0.16, 'triangle', 0.18);
            }} else {{
                tone(880, 0.00, 0.10, 'sine', 0.15);
                tone(1174, 0.11, 0.12, 'sine', 0.14);
            }}
        }} catch (e) {{}}
    }})();
    </script>
    """, height=0)


def calc_distance_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def default_emergency_vehicles():
    return [
        {"unit": "AMB-01", "type": "Ambulance", "lat": 28.9845, "lon": 77.7064, "target_lat": 30.0668, "target_lon": 79.0193, "target_name": "Flood Alert (Uttarakhand)", "severity": "Critical", "speed_kmh": 48.0, "status": "En Route"},
        {"unit": "RESCUE-02", "type": "Rapid Response", "lat": 26.8467, "lon": 80.9462, "target_lat": 30.0668, "target_lon": 79.0193, "target_name": "Flood Alert (Uttarakhand)", "severity": "Critical", "speed_kmh": 45.0, "status": "En Route"},
        {"unit": "MED-03", "type": "Medical Van", "lat": 21.1702, "lon": 72.8311, "target_lat": 22.2587, "target_lon": 71.1924, "target_name": "Earthquake (Gujarat)", "severity": "Warning", "speed_kmh": 42.0, "status": "En Route"},
        {"unit": "COMMS-04", "type": "Comms Unit", "lat": 22.7196, "lon": 75.8577, "target_lat": 21.1458, "target_lon": 79.0882, "target_name": "Normal Zone", "severity": "Normal", "speed_kmh": 40.0, "status": "Standby"},
    ]


def enrich_vehicles():
    rows = []
    for v in st.session_state.vehicles:
        dist_km = calc_distance_km(v["lat"], v["lon"], v["target_lat"], v["target_lon"])
        eta_min = max(1, round((dist_km / max(v["speed_kmh"], 1.0)) * 60))
        rows.append({
            **v,
            "distance_km": round(dist_km, 1),
            "eta_min": eta_min,
            "mid_lat": round((v["lat"] + v["target_lat"]) / 2.0, 4),
            "mid_lon": round((v["lon"] + v["target_lon"]) / 2.0, 4),
        })
    return rows


def init_eoc_state():
    if "active_nav" not in st.session_state:
        st.session_state.active_nav = "📊 Dashboard"
    if "show_all_incidents" not in st.session_state:
        st.session_state.show_all_incidents = False
    if "feed_filter" not in st.session_state:
        st.session_state.feed_filter = "All"

    st.session_state.alert_muted = False
    st.session_state.alert_sound_mode = ""
    st.session_state.alert_sound_nonce = 0

    st.session_state.lives_saved = 1240
    st.session_state.sos_active = False
    st.session_state.sos_zone = "Uttarakhand Sector-4"
    st.session_state.sos_lat = 30.1500
    st.session_state.sos_lon = 79.2000
    st.session_state.sos_count = 0

    st.session_state.call_active = False
    st.session_state.call_target = "112 — National Emergency SOS"
    st.session_state.call_started_at = ""
    st.session_state.call_muted = False

    st.session_state.active_incidents = 3
    st.session_state.incident_delta = "+1"
    st.session_state.people_at_risk = 24850
    st.session_state.response_teams = 12
    st.session_state.resources_available = 78
    st.session_state.stats_counts = {
        "Flood": 12,
        "Earthquake": 8,
        "Fire": 6,
        "Storm": 4,
    }
    st.session_state.alloc_pct = {
        "Available": 78,
        "In Use": 15,
        "Reserved": 7,
    }
    st.session_state.feed_items = [
        {"time": "14:32", "title": "Severe Flood in Uttarakhand", "sub": "Evacuation in progress...", "color": "#ef4444", "level": "Critical", "disaster": "Flood"},
        {"time": "14:28", "title": "Earthquake in Gujarat", "sub": "Magnitude: 6.1", "color": "#f59e0b", "level": "Warning", "disaster": "Earthquake"},
        {"time": "14:25", "title": "Forest Fire in Madhya Pradesh", "sub": "Under control", "color": "#10b981", "level": "Normal", "disaster": "Fire"},
    ]
    st.session_state.messages_list = [
        {"time": "14:32", "sender": "SOS Beacon", "channel": "All Units", "msg": "SOS Distress Signal received from Uttarakhand Sector-4 — immediate boat & medical support requested.", "is_sos": True},
        {"time": "14:29", "sender": "Logistics Agent", "channel": "Rescue Teams", "msg": "AMB-01 and RESCUE-02 routed toward high-risk flood zone.", "is_sos": False},
        {"time": "14:25", "sender": "Communication Agent", "channel": "All Units", "msg": "Emergency advisory broadcast active for nearby relief centers.", "is_sos": False},
    ]
    st.session_state.agents_list = [
        {"name": "Triage Agent", "desc": "Analyzing affected areas...", "pct": 85},
        {"name": "Logistics Agent", "desc": "Allocating resources...", "pct": 78},
        {"name": "Communication Agent", "desc": "Sending alerts...", "pct": 90},
    ]
    st.session_state.timeline_list = [
        ("14:20", "Incident Detected - Flood in Uttarakhand", "#22d3ee"),
        ("14:25", "Teams Deployed", "#22d3ee"),
        ("14:30", "Relief Operation Started", "#22d3ee"),
        ("14:35", "Situation Under Control (Expected)", "#10b981"),
    ]
    st.session_state.vehicles = default_emergency_vehicles()
    st.session_state.last_updated = "14 Nov 2026, 14:35:22"


def queue_alert_sound(mode):
    st.session_state.alert_sound_mode = mode
    st.session_state.alert_sound_nonce = st.session_state.get("alert_sound_nonce", 0) + 1


def save_snapshot():
    payload = {
        "updated_at": datetime.now().isoformat(),
        "lives_saved": st.session_state.lives_saved,
        "sos_active": st.session_state.sos_active,
        "sos_zone": st.session_state.sos_zone,
        "call_active": st.session_state.call_active,
        "call_target": st.session_state.call_target,
        "active_incidents": st.session_state.active_incidents,
        "people_at_risk": st.session_state.people_at_risk,
        "response_teams": st.session_state.response_teams,
        "resources_available": st.session_state.resources_available,
        "stats": st.session_state.stats_counts,
        "allocation": st.session_state.alloc_pct,
        "vehicles": enrich_vehicles(),
        "feed": st.session_state.feed_items,
        "messages": st.session_state.messages_list,
        "timeline": st.session_state.timeline_list,
    }
    try:
        COORD_LOG_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        conn = sqlite3.connect(DB_PATH)
        conn.execute("CREATE TABLE IF NOT EXISTS eoc_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, payload TEXT)")
        conn.execute("INSERT INTO eoc_runs (ts, payload) VALUES (?, ?)", (payload["updated_at"], json.dumps(payload)))
        conn.commit()
        conn.close()
    except Exception:
        pass


def log_lives_saved(increment=25):
    now_hm = datetime.now().strftime("%H:%M")
    st.session_state.lives_saved += increment
    st.session_state.people_at_risk = max(0, st.session_state.people_at_risk - increment)
    st.session_state.messages_list.insert(0, {
        "time": now_hm,
        "sender": "Relief Command",
        "channel": "All Units",
        "msg": f"+{increment} lives evacuated/rescued. Total Lives Saved: {st.session_state.lives_saved:,}.",
        "is_sos": False,
    })
    st.session_state.timeline_list.append((now_hm, f"+{increment} Lives Saved (Total: {st.session_state.lives_saved:,})", "#10b981"))
    st.session_state.timeline_list = st.session_state.timeline_list[-5:]
    queue_alert_sound("incident")
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def send_command_message(sender, channel, msg_text, is_sos=False):
    clean_msg = msg_text.strip()
    if not clean_msg:
        return
    now_hm = datetime.now().strftime("%H:%M")
    st.session_state.messages_list.insert(0, {
        "time": now_hm,
        "sender": sender,
        "channel": channel,
        "msg": clean_msg,
        "is_sos": is_sos,
    })
    st.session_state.messages_list = st.session_state.messages_list[:12]
    queue_alert_sound("sos" if is_sos else "message")
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def start_sos_call(target_label, custom_num="", zone_name=""):
    now_hm = datetime.now().strftime("%H:%M")
    now_hms = datetime.now().strftime("%H:%M:%S")
    final_target = custom_num.strip() if custom_num.strip() else target_label
    st.session_state.call_active = True
    st.session_state.call_target = final_target
    st.session_state.call_started_at = now_hms
    st.session_state.call_muted = False
    if zone_name.strip():
        st.session_state.sos_zone = zone_name.strip()

    st.session_state.messages_list.insert(0, {
        "time": now_hm,
        "sender": "📞 SOS Call Line",
        "channel": final_target,
        "msg": f"Emergency SOS voice call connected with {final_target} regarding {st.session_state.sos_zone}.",
        "is_sos": True,
    })
    st.session_state.timeline_list.append((now_hm, f"📞 SOS Call Connected → {final_target}", "#34d399"))
    st.session_state.timeline_list = st.session_state.timeline_list[-5:]
    queue_alert_sound("sos")
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def end_sos_call():
    now_hm = datetime.now().strftime("%H:%M")
    prev_target = st.session_state.call_target
    st.session_state.call_active = False
    st.session_state.call_muted = False
    st.session_state.messages_list.insert(0, {
        "time": now_hm,
        "sender": "📞 SOS Call Line",
        "channel": prev_target,
        "msg": f"SOS call with {prev_target} ended and logged to incident record.",
        "is_sos": False,
    })
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def trigger_live_sos(zone_name="Uttarakhand Sector-4", note="Urgent SOS distress call — immediate rescue required", siren_mode="red_alert_siren"):
    now_hm = datetime.now().strftime("%H:%M")
    st.session_state.sos_active = True
    st.session_state.sos_zone = zone_name.strip() or "Emergency SOS Zone"
    st.session_state.sos_count += 1
    st.session_state.active_incidents += 1
    st.session_state.incident_delta = f"+{1 + st.session_state.sos_count}"
    st.session_state.people_at_risk += 350
    st.session_state.response_teams += 1
    st.session_state.stats_counts["Flood"] += 1

    st.session_state.feed_items.insert(0, {
        "time": now_hm,
        "title": f"🚨 LIVE SOS: {st.session_state.sos_zone}",
        "sub": note.strip() or "Immediate emergency dispatch active",
        "color": "#ef4444",
        "level": "Critical",
        "disaster": "Flood",
    })
    st.session_state.messages_list.insert(0, {
        "time": now_hm,
        "sender": "🚨 LIVE SOS",
        "channel": "All Units",
        "msg": f"SOS ALERT [{st.session_state.sos_zone}]: {note.strip() or 'Immediate rescue requested!'}",
        "is_sos": True,
    })
    st.session_state.timeline_list.append((now_hm, f"🚨 LIVE SOS Triggered - {st.session_state.sos_zone}", "#ef4444"))
    st.session_state.timeline_list = st.session_state.timeline_list[-5:]
    queue_alert_sound(siren_mode)
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def clear_live_sos():
    now_hm = datetime.now().strftime("%H:%M")
    st.session_state.sos_active = False
    st.session_state.messages_list.insert(0, {
        "time": now_hm,
        "sender": "Command Center",
        "channel": "All Units",
        "msg": f"SOS beacon for {st.session_state.sos_zone} marked as Acknowledged / Stabilized.",
        "is_sos": False,
    })
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def add_live_incident(title, sub, level, disaster_type, risk_add):
    color_map = {"Critical": "#ef4444", "Warning": "#f59e0b", "Normal": "#10b981"}
    now_hm = datetime.now().strftime("%H:%M")
    st.session_state.feed_items.insert(0, {
        "time": now_hm,
        "title": title.strip(),
        "sub": sub.strip() or "Active emergency alert logged",
        "color": color_map.get(level, "#ef4444"),
        "level": level,
        "disaster": disaster_type,
    })
    st.session_state.active_incidents += 1
    st.session_state.incident_delta = "+1"
    st.session_state.people_at_risk += max(0, int(risk_add))
    if disaster_type in st.session_state.stats_counts:
        st.session_state.stats_counts[disaster_type] += 1
    st.session_state.timeline_list.append((now_hm, f"New Incident Logged - {title.strip()}", color_map.get(level, "#22d3ee")))
    st.session_state.timeline_list = st.session_state.timeline_list[-5:]
    if level == "Critical":
        queue_alert_sound("sos")
    elif level == "Warning":
        queue_alert_sound("warning")
    else:
        queue_alert_sound("incident")
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def trigger_simulation_step():
    st.session_state.active_incidents += 1
    st.session_state.incident_delta = "+1"
    st.session_state.people_at_risk += 420
    st.session_state.response_teams += 1
    st.session_state.stats_counts["Flood"] += 1
    for v in st.session_state.vehicles:
        v["lat"] += (v["target_lat"] - v["lat"]) * 0.28
        v["lon"] += (v["target_lon"] - v["lon"]) * 0.28
        v["status"] = "En Route"
    queue_alert_sound("incident")
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def trigger_dispatch_teams():
    st.session_state.response_teams += 2
    st.session_state.resources_available = max(50, st.session_state.resources_available - 3)
    st.session_state.alloc_pct["Available"] = st.session_state.resources_available
    st.session_state.alloc_pct["In Use"] += 3
    for v in st.session_state.vehicles:
        v["lat"] += (v["target_lat"] - v["lat"]) * 0.22
        v["lon"] += (v["target_lon"] - v["lon"]) * 0.22
        v["status"] = "Dispatched"
    send_command_message("Logistics Agent", "Rescue Teams", "Response teams dispatched with updated route & relief kit.")
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %H:%M:%S")
    save_snapshot()


def build_monitoring_map_html(map_style, show_critical, show_warning, show_normal, show_vehicles, zoom_level, sos_active, sos_zone, sos_lat, sos_lon):
    if map_style == "Street Map":
        tile_url = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        tile_attr = "&copy; OpenStreetMap contributors"
    elif map_style == "Dark Map":
        tile_url = "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        tile_attr = "&copy; OpenStreetMap &copy; CARTO"
    else:
        tile_url = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        tile_attr = "Tiles &copy; Esri World Imagery"

    markers = []
    if show_critical:
        markers.append({"lat": 30.0668, "lon": 79.0193, "label": "Flood Alert (Uttarakhand)", "color": "#ef4444", "sev": "Critical"})
    if show_warning:
        markers.append({"lat": 22.2587, "lon": 71.1924, "label": "Earthquake (Gujarat)", "color": "#f59e0b", "sev": "Warning"})
    if show_normal:
        markers.append({"lat": 21.1458, "lon": 79.0882, "label": "Normal", "color": "#10b981", "sev": "Normal"})

    active_sevs = set()
    if show_critical:
        active_sevs.add("Critical")
    if show_warning:
        active_sevs.add("Warning")
    if show_normal:
        active_sevs.add("Normal")

    veh_rows = [r for r in enrich_vehicles() if show_vehicles and r["severity"] in active_sevs]
    sos_payload = {
        "active": sos_active,
        "zone": sos_zone,
        "lat": sos_lat,
        "lon": sos_lon,
    }

    return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  html, body, #map {{ height: 100%; width: 100%; margin: 0; padding: 0; background: #0B1220; font-family: 'Segoe UI', sans-serif; }}
  .static-legend {{
    position: absolute; top: 10px; right: 10px; z-index: 999;
    background: #111B2E; border: 1px solid #64748B;
    border-radius: 10px; padding: 6px 10px; color: #F1F5F9; font-size: 11px;
  }}
  .map-badge {{
    background: rgba(17, 27, 46, 0.95); border: 1px solid #94A3B8;
    color: #FFFFFF; padding: 2px 7px; border-radius: 6px; font-size: 10.5px; font-weight: 700; white-space: nowrap;
  }}
  .sos-badge {{
    background: #dc2626; border: 1.5px solid #fca5a5;
    color: #ffffff; padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 800; white-space: nowrap;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.85);
  }}
  .veh-badge {{
    background: #0284C7; border: 1.5px solid #22D3EE;
    color: #FFFFFF; padding: 2px 7px; border-radius: 6px; font-size: 10.5px; font-weight: 800; white-space: nowrap;
    box-shadow: 0 0 10px rgba(34, 211, 238, 0.55);
  }}
  .km-pill {{
    background: #047857; border: 1px solid #6EE7B7;
    color: #FFFFFF; padding: 1px 5px; border-radius: 5px; font-size: 9.5px; font-weight: 800; white-space: nowrap;
  }}
</style>
</head>
<body>
<div id="map"></div>
<div class="static-legend">
  <span style="color:#ef4444;">●</span> Critical &nbsp;
  <span style="color:#f59e0b;">●</span> Warning &nbsp;
  <span style="color:#10b981;">●</span> Normal &nbsp;
  <span style="color:#22d3ee;">■</span> Vehicle
</div>
<script>
  const markersData = {json.dumps(markers)};
  const vehiclesData = {json.dumps(veh_rows)};
  const sosInfo = {json.dumps(sos_payload)};
  const map = L.map('map').setView([24.5, 77.5], {zoom_level});
  L.tileLayer('{tile_url}', {{ attribution: '{tile_attr}', maxZoom: 18 }}).addTo(map);

  markersData.forEach((m) => {{
    L.circle([m.lat, m.lon], {{
      radius: 150000, color: m.color, weight: 1.5, fillColor: m.color, fillOpacity: 0.22
    }}).addTo(map);

    L.circleMarker([m.lat, m.lon], {{
      radius: 9, color: '#ffffff', weight: 2, fillColor: m.color, fillOpacity: 0.96
    }})
    .bindTooltip(`<span class="map-badge">${{m.label}}</span>`, {{ permanent: true, direction: 'top', offset: [0, -10] }})
    .addTo(map);
  }});

  if (sosInfo.active) {{
    L.circle([sosInfo.lat, sosInfo.lon], {{
      radius: 220000, color: '#ef4444', weight: 2.5, dashArray: '5, 5', fillColor: '#ef4444', fillOpacity: 0.26
    }}).addTo(map);
    L.circleMarker([sosInfo.lat, sosInfo.lon], {{
      radius: 11, color: '#ffffff', weight: 2.5, fillColor: '#dc2626', fillOpacity: 1.0
    }})
    .bindTooltip(`<span class="sos-badge">🚨 LIVE SOS: ${{sosInfo.zone}}</span>`, {{ permanent: true, direction: 'bottom', offset: [0, 10] }})
    .addTo(map);
  }}

  vehiclesData.forEach((v) => {{
    L.circleMarker([v.lat, v.lon], {{
      radius: 8, color: '#ffffff', weight: 2, fillColor: '#06b6d4', fillOpacity: 1.0
    }})
    .bindPopup(
      `<b>🚑 ${{v.unit}}</b> (${{v.type}})<br>` +
      `Status: <b>${{v.status}}</b><br>` +
      `Target: ${{v.target_name}}<br>` +
      `Distance: <b>${{v.distance_km}} km</b> (ETA ${{v.eta_min}} min)`
    )
    .bindTooltip(`<span class="veh-badge">🚑 ${{v.unit}} • ${{v.distance_km}} km</span>`, {{ permanent: true, direction: 'right', offset: [8, 0] }})
    .addTo(map);

    L.polyline([[v.lat, v.lon], [v.target_lat, v.target_lon]], {{
      color: '#22d3ee', weight: 2.5, dashArray: '6, 6', opacity: 0.92
    }}).addTo(map);

    L.marker([v.mid_lat, v.mid_lon], {{
      icon: L.divIcon({{
        className: 'km-wrap',
        html: `<span class="km-pill">${{v.distance_km}} km • ${{v.eta_min}}m</span>`,
        iconSize: [78, 18]
      }})
    }}).addTo(map);
  }});
</script>
</body>
</html>
"""


if "active_incidents" not in st.session_state:
    init_eoc_state()
    save_snapshot()

if st.session_state.get("alert_sound_mode"):
    play_live_alert_sound(st.session_state.alert_sound_mode, st.session_state.alert_sound_nonce)
    st.session_state.alert_sound_mode = ""

veh_telemetry = enrich_vehicles()

# Left Navigation Sidebar with Logo "Multi-Agent Disaster Response System" & Unique Menu Icons
with st.sidebar:
    st.markdown("""
    <div class="cmd-logo-box">
        <div style="font-size:1.15rem; font-weight:800; color:#FFFFFF;">🛡️ Multi-Agent Disaster Response System</div>
        <div style="font-size:0.78rem; color:#CBD5E1; margin-top:3px;">Multi-Agent Tactical Operations</div>
    </div>
    """, unsafe_allow_html=True)

    nav_items = [
        "📊 Dashboard",
        "📡 Live Monitor",
        "🤖 AI Agents",
        "🚑 Resources",
        "📑 Reports",
        "⚙️ Settings",
        "ℹ️ About",
    ]
    picked_nav = st.radio(
        "Navigation",
        nav_items,
        index=nav_items.index(st.session_state.active_nav),
        label_visibility="collapsed",
    )
    if picked_nav != st.session_state.active_nav:
        st.session_state.active_nav = picked_nav
        st.rerun()

    st.markdown(f"""
    <div class="static-meta-box">
        <div style="color:#E2E8F0; font-weight:700; font-size:0.88rem;">● System Online (Static Status)</div>
        <div style="color:#10B981; font-weight:800; font-size:0.84rem; margin-top:6px;">💚 Lives Saved: {st.session_state.lives_saved:,}</div>
        <div style="color:#94A3B8; font-size:0.74rem; margin-top:6px;">Last Updated:</div>
        <div style="color:#FFFFFF; font-size:0.78rem; font-weight:600;">{st.session_state.last_updated}</div>
    </div>
    """, unsafe_allow_html=True)

# Top Header Bar
st.markdown(f"""
<div class="eoc-top-bar">
    <div>
        <div style="font-size:1.5rem; font-weight:800; color:#FFFFFF;">
            🛡️ Multi-Agent Disaster Response System
        </div>
        <div style="font-size:0.86rem; color:#CBD5E1;">
            Monitor • Analyze • Coordinate • Respond
        </div>
    </div>
    <div style="display:flex; gap:12px; align-items:center; flex-wrap:wrap; font-size:0.85rem;">
        <span style="background:rgba(16,185,129,0.16); border:1px solid #34D399; color:#6EE7B7; padding:4px 10px; border-radius:12px; font-weight:700;">
            💚 Lives Saved: {st.session_state.lives_saved:,}
        </span>
        <span style="background:#16243D; border:1px solid #475569; color:#E2E8F0; padding:4px 10px; border-radius:12px;">
            🕒 {st.session_state.last_updated}
        </span>
        <span style="background:rgba(16,185,129,0.2); border:1px solid #10b981; color:#6ee7b7; padding:4px 12px; border-radius:12px; font-weight:700;">
            ● Live
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# Live Alert Sound Control Strip (Red Alert Siren + Warning Sound + SOS Siren + Mute Toggle)
al_s1, al_s2, al_s3, al_s4, al_s5 = st.columns([1.6, 1.0, 0.9, 0.85, 0.75])
sound_status_txt = "🔇 Alert Sound: Muted" if st.session_state.alert_muted else "🔊 Alert Sound: Active"
al_s1.markdown(f"""
<div class="sos-standby-banner" style="margin-bottom:0;">
    <span style="color:#67E8F9; font-size:0.84rem; font-weight:700;">{sound_status_txt}</span>
</div>
""", unsafe_allow_html=True)
if al_s2.button("🚨 Red Siren"):
    queue_alert_sound("red_alert_siren")
    st.rerun()
if al_s3.button("⚠️ Warning"):
    queue_alert_sound("warning")
    st.rerun()
if al_s4.button("🔔 SOS Pulse"):
    queue_alert_sound("sos")
    st.rerun()
mute_btn_lbl = "🔊 Unmute" if st.session_state.alert_muted else "🔇 Mute"
if al_s5.button(mute_btn_lbl):
    st.session_state.alert_muted = not st.session_state.alert_muted
    st.rerun()

st.write("")

# Live SOS Control Bar
if st.session_state.sos_active:
    st.markdown(f"""
    <div class="sos-active-banner">
        <div style="font-weight:800; color:#FFFFFF; font-size:0.95rem;">
            🚨 LIVE SOS ACTIVE — {st.session_state.sos_zone} (Alerts Sent: {st.session_state.sos_count})
        </div>
        <div style="color:#FECACA; font-size:0.8rem; margin-top:2px;">
            Emergency beacon & response routing active on map and command message feed.
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="sos-standby-banner">
        <span style="color:#CBD5E1; font-size:0.84rem; font-weight:600;">🚨 Live SOS Beacon:</span>
        <span style="color:#6EE7B7; font-size:0.84rem; font-weight:700;">Standby — Ready for instant distress broadcast</span>
    </div>
    """, unsafe_allow_html=True)

sos_c1, sos_c2, sos_c3, sos_c4 = st.columns([1.4, 1.8, 0.9, 0.9])
sos_zone_in = sos_c1.text_input("SOS Zone", value=st.session_state.sos_zone, label_visibility="collapsed", placeholder="SOS Zone")
sos_note_in = sos_c2.text_input("SOS Details", value="", label_visibility="collapsed", placeholder="Enter SOS distress message or location...")
if sos_c3.button("🚨 Trigger Live SOS"):
    trigger_live_sos(sos_zone_in, sos_note_in, siren_mode="red_alert_siren")
    st.rerun()
if sos_c4.button("🛑 Clear SOS"):
    clear_live_sos()
    st.rerun()

# SOS Voice / Dispatch Call Option Panel
if st.session_state.call_active:
    mute_badge = "🔇 Muted" if st.session_state.call_muted else "🎙️ Mic Live"
    st.markdown(f"""
    <div class="sos-call-live">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div>
                <div style="font-weight:800; color:#6EE7B7; font-size:0.95rem;">
                    📞 SOS CALL CONNECTED → {st.session_state.call_target}
                </div>
                <div style="color:#E2E8F0; font-size:0.78rem; margin-top:2px;">
                    Started at: <strong>{st.session_state.call_started_at}</strong> &nbsp;|&nbsp; Zone: <strong>{st.session_state.sos_zone}</strong> &nbsp;|&nbsp; {mute_badge}
                </div>
            </div>
            <span style="background:rgba(16,185,129,0.22); border:1px solid #34D399; color:#A7F3D0; padding:3px 10px; border-radius:12px; font-size:0.76rem; font-weight:700;">
                ● On Call
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    cc1, cc2, cc3 = st.columns([1.4, 1.3, 1.3])
    mute_label = "🎙️ Unmute Mic" if st.session_state.call_muted else "🔇 Mute Mic"
    if cc1.button(mute_label):
        st.session_state.call_muted = not st.session_state.call_muted
        st.rerun()
    if cc2.button("📢 Broadcast Call Note"):
        send_command_message("📞 SOS Call Line", st.session_state.call_target, f"Active call update for {st.session_state.sos_zone}: rescue coordinates confirmed.", is_sos=True)
        st.rerun()
    if cc3.button("📴 End Call"):
        end_sos_call()
        st.rerun()
else:
    st.markdown('<div class="sos-call-card"><div style="font-weight:700; color:#7DD3FC; font-size:0.88rem; margin-bottom:6px;">📞 Emergency SOS Call Option</div>', unsafe_allow_html=True)
    dc1, dc2, dc3 = st.columns([1.8, 1.4, 1.1])
    call_preset = dc1.selectbox(
        "Emergency Line",
        [
            "112 — National Emergency SOS",
            "1078 — NDRF Disaster Control",
            "108 — Emergency Ambulance",
            "101 — Fire & Rescue HQ",
        ],
        label_visibility="collapsed",
    )
    custom_call_in = dc2.text_input("Custom Number / Unit", value="", label_visibility="collapsed", placeholder="Custom number or unit (optional)...")
    if dc3.button("📞 Start SOS Call"):
        start_sos_call(call_preset, custom_call_in, sos_zone_in)
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

st.write("")

# Functional Action Buttons Row
btn1, btn2, btn3, btn4, btn5 = st.columns(5)
if btn1.button("▶ Run Simulation"):
    trigger_simulation_step()
    st.rerun()
if btn2.button("🚑 Dispatch Teams"):
    trigger_dispatch_teams()
    st.rerun()
if btn3.button("↻ Reset State"):
    init_eoc_state()
    save_snapshot()
    st.rerun()
if btn4.button("💾 Save Snapshot"):
    save_snapshot()
    st.rerun()
with btn5:
    st.download_button(
        label="⬇️ Export Report",
        data=json.dumps({
            "lives_saved": st.session_state.lives_saved,
            "sos_active": st.session_state.sos_active,
            "sos_zone": st.session_state.sos_zone,
            "call_active": st.session_state.call_active,
            "call_target": st.session_state.call_target,
            "active_incidents": st.session_state.active_incidents,
            "people_at_risk": st.session_state.people_at_risk,
            "response_teams": st.session_state.response_teams,
            "resources_available": st.session_state.resources_available,
            "vehicles": veh_telemetry,
            "stats": st.session_state.stats_counts,
            "allocation": st.session_state.alloc_pct,
            "feed": st.session_state.feed_items,
            "messages": st.session_state.messages_list,
            "timeline": st.session_state.timeline_list,
        }, indent=2),
        file_name="eoc_status_report.json",
        mime="application/json",
    )

st.write("")

# Top 4 KPI Cards (Separate Colour Themes + 12px Corners)
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""
    <div class="kpi-crimson">
        <div style="color:#FDA4AF; font-size:0.84rem; font-weight:700;">Active Incidents</div>
        <div style="font-size:1.85rem; font-weight:800; color:#FFFFFF; margin-top:2px;">
            {st.session_state.active_incidents} <span style="font-size:0.88rem; color:#FB7185;">↑ {st.session_state.incident_delta}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-cyan">
        <div style="color:#67E8F9; font-size:0.84rem; font-weight:700;">People at Risk</div>
        <div style="font-size:1.85rem; font-weight:800; color:#22D3EE; margin-top:2px;">
            {st.session_state.people_at_risk:,}
        </div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-emerald">
        <div style="color:#6EE7B7; font-size:0.84rem; font-weight:700;">Response Teams</div>
        <div style="font-size:1.85rem; font-weight:800; color:#34D399; margin-top:2px;">
            {st.session_state.response_teams}
        </div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-violet">
        <div style="color:#D8B4FE; font-size:0.84rem; font-weight:700;">Resources Available</div>
        <div style="font-size:1.85rem; font-weight:800; color:#C084FC; margin-top:2px;">
            {st.session_state.resources_available}%
        </div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# Expanded Full Live Incident Feed Panel when "View All" button is clicked
if st.session_state.show_all_incidents:
    st.markdown('<div class="sec-feed">', unsafe_allow_html=True)
    hdr_l, hdr_r = st.columns([4, 1])
    hdr_l.markdown("### 📡 All Live Incidents & Quick Dispatch")
    if hdr_r.button("✖ Close View All"):
        st.session_state.show_all_incidents = False
        st.rerun()

    with st.form("add_incident_form", clear_on_submit=True):
        c_title, c_sub, c_lvl, c_dis, c_risk = st.columns([1.5, 1.5, 0.9, 0.9, 0.8])
        new_title = c_title.text_input("Incident Title", placeholder="e.g., Flash Flood in Gaya")
        new_sub = c_sub.text_input("Status / Details", placeholder="e.g., NDRF boats en route...")
        new_lvl = c_lvl.selectbox("Severity", ["Critical", "Warning", "Normal"])
        new_dis = c_dis.selectbox("Disaster Type", ["Flood", "Earthquake", "Fire", "Storm"])
        new_risk = c_risk.number_input("People at Risk", min_value=0, max_value=100000, value=250, step=50)
        submitted = st.form_submit_button("➕ Add to Live Feed")
        if submitted and new_title.strip():
            add_live_incident(new_title, new_sub, new_lvl, new_dis, new_risk)
            st.rerun()

    st.dataframe(pd.DataFrame(st.session_state.feed_items), use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

if st.session_state.active_nav != "📊 Dashboard":
    with st.expander(f"📌 {st.session_state.active_nav} Details", expanded=True):
        st.dataframe(pd.DataFrame(veh_telemetry), use_container_width=True, hide_index=True)

# Middle Section: Map + Emergency Vehicles (Left) | Functional Live Incident Feed & AI Agent Coordination (Right)
map_col, feed_col = st.columns([1.85, 1.15])

with map_col:
    st.markdown("""
    <div class="sec-map">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:8px;">
            <span style="font-weight:700; color:#67E8F9; font-size:1.02rem;">📍 Disaster Monitoring Map & Emergency Vehicles</span>
            <span style="font-size:0.78rem; color:#CBD5E1; background:#111B2E; padding:3px 9px; border-radius:12px; border:1px solid #475569;">
                Static Legend: ● Critical ● Warning ● Normal ■ Vehicle
            </span>
        </div>
    """, unsafe_allow_html=True)

    mc1, mc2, mc3, mc4, mc5 = st.columns([1.1, 0.75, 0.75, 0.75, 0.95])
    m_layer = mc1.selectbox("Map Layer", ["Satellite", "Street Map", "Dark Map"], label_visibility="collapsed")
    c_on = mc2.checkbox("Critical", value=True)
    w_on = mc3.checkbox("Warning", value=True)
    n_on = mc4.checkbox("Normal", value=True)
    v_on = mc5.checkbox("Vehicles", value=True)

    components.html(
        build_monitoring_map_html(
            m_layer,
            c_on,
            w_on,
            n_on,
            v_on,
            5,
            st.session_state.sos_active,
            st.session_state.sos_zone,
            st.session_state.sos_lat,
            st.session_state.sos_lon,
        ),
        height=320,
    )

    v_cols = st.columns(4)
    for idx, v in enumerate(veh_telemetry[:4]):
        with v_cols[idx]:
            st.markdown(f"""
            <div class="veh-chip-box">
                <div style="font-weight:800; color:#67E8F9;">🚑 {v['unit']}</div>
                <div style="color:#E2E8F0;">→ {v['target_name'].split(' ')[0]}</div>
                <div style="color:#6EE7B7; font-weight:700;">{v['distance_km']} km • {v['eta_min']}m</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(f"<div style='font-size:0.76rem; color:#94A3B8; margin-top:6px;'>🕒 Last Updated: {st.session_state.last_updated}</div></div>", unsafe_allow_html=True)

with feed_col:
    st.markdown('<div class="sec-feed">', unsafe_allow_html=True)
    ft_l, ft_r = st.columns([1.8, 1.0])
    ft_l.markdown('<div style="font-weight:700; color:#FDBA74; padding-top:4px;">📡 Live Incident Feed</div>', unsafe_allow_html=True)
    btn_label = "Hide All ↑" if st.session_state.show_all_incidents else "View All →"
    if ft_r.button(btn_label, key="btn_view_all_feed"):
        st.session_state.show_all_incidents = not st.session_state.show_all_incidents
        st.rerun()

    fl_cols = st.columns(4)
    for f_name, f_col in zip(["All", "Critical", "Warning", "Normal"], fl_cols):
        if f_col.button(f_name, key=f"feed_flt_{f_name}"):
            st.session_state.feed_filter = f_name
            if f_name == "Warning":
                queue_alert_sound("warning")
            elif f_name == "Critical":
                queue_alert_sound("sos")
            st.rerun()

    filtered_feed = (
        st.session_state.feed_items
        if st.session_state.feed_filter == "All"
        else [x for x in st.session_state.feed_items if x.get("level") == st.session_state.feed_filter]
    )

    if not filtered_feed:
        st.markdown(f'<div class="feed-row" style="color:#CBD5E1; font-size:0.78rem;">No {st.session_state.feed_filter} incidents right now.</div>', unsafe_allow_html=True)

    for item in filtered_feed[:4]:
        st.markdown(f"""
        <div class="feed-row">
            <div style="font-size:0.82rem; font-weight:700; color:#FFFFFF;">
                <span style="color:{item['color']};">●</span> {item['time']} &nbsp; {item['title']}
            </div>
            <div style="font-size:0.76rem; color:#CBD5E1; margin-top:2px;">{item['sub']}</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="sec-agents">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <span style="font-weight:700; color:#5EEAD4;">🤖 AI Agent Coordination</span>
            <span style="background:rgba(45,212,191,0.18); border:1px solid #2dd4bf; color:#99F6E4; font-size:0.72rem; font-weight:700; padding:2px 9px; border-radius:12px;">Active</span>
        </div>
    """, unsafe_allow_html=True)
    for ag in st.session_state.agents_list:
        st.markdown(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
            <div>
                <div style="font-size:0.82rem; font-weight:700; color:#FFFFFF;">{ag['name']}</div>
                <div style="font-size:0.73rem; color:#CBD5E1;">{ag['desc']}</div>
            </div>
            <span style="color:#2DD4BF; font-weight:700;">✔</span>
        </div>
        """, unsafe_allow_html=True)
        st.progress(ag["pct"] / 100.0)
    st.markdown("</div>", unsafe_allow_html=True)

# Command Messages Section (SOS & Field Comms)
st.markdown('<div class="sec-msg"><div style="font-weight:700; color:#7DD3FC; margin-bottom:8px;">💬 Live SOS & Dispatch Messages</div>', unsafe_allow_html=True)

pr1, pr2, pr3 = st.columns(3)
if pr1.button("🆘 Preset: SOS Evacuation"):
    trigger_live_sos(st.session_state.sos_zone, "Immediate evacuation & boat rescue required at SOS point.", siren_mode="sos")
    st.rerun()
if pr2.button("🚑 Preset: Unit En Route"):
    send_command_message("Logistics Agent", "Rescue Teams", "Emergency medical & rescue unit confirmed en route with ETA update.")
    st.rerun()
if pr3.button("✅ Preset: Zone Safe"):
    send_command_message("Triage Agent", "All Units", "Sector perimeter cleared and safe shelter established.")
    st.rerun()

with st.form("send_cmd_msg_form", clear_on_submit=True):
    m_c1, m_c2, m_c3, m_c4 = st.columns([1.1, 1.1, 2.6, 0.9])
    msg_sender = m_c1.selectbox("Sender", ["Command Center", "Triage Agent", "Logistics Agent", "Communication Agent", "Field Team"], label_visibility="collapsed")
    msg_chan = m_c2.selectbox("Channel", ["All Units", "SOS Beacon", "Rescue Teams", "Medical Wing"], label_visibility="collapsed")
    msg_body = m_c3.text_input("Message", placeholder="Type emergency or coordination message...", label_visibility="collapsed")
    msg_send = m_c4.form_submit_button("📤 Send")
    if msg_send and msg_body.strip():
        send_command_message(msg_sender, msg_chan, msg_body, is_sos=(msg_chan == "SOS Beacon"))
        st.rerun()

for m in st.session_state.messages_list[:5]:
    b_cls = "msg-bubble-sos" if m.get("is_sos") else "msg-bubble"
    st.markdown(f"""
    <div class="{b_cls}">
        <div style="display:flex; justify-content:space-between; font-size:0.74rem; color:#94A3B8;">
            <span><strong style="color:#FFFFFF;">{m['sender']}</strong> → <span style="color:#67E8F9;">{m['channel']}</span></span>
            <span>🕒 {m['time']}</span>
        </div>
        <div style="color:#F8FAFC; margin-top:3px;">{m['msg']}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# Bottom Row: Pointed Disaster Graph (Left), Resource Allocation (Center), Response Timeline (Right)
b1, b2, b3 = st.columns([1.0, 1.0, 1.2])

with b1:
    st.markdown('<div class="sec-stats"><div style="font-weight:700; color:#93C5FD; margin-bottom:6px;">📍 Pointed Disaster Statistics</div>', unsafe_allow_html=True)
    df_stats = pd.DataFrame({
        "Disaster": list(st.session_state.stats_counts.keys()),
        "Count": list(st.session_state.stats_counts.values()),
    })
    color_scale = alt.Scale(
        domain=["Flood", "Earthquake", "Fire", "Storm"],
        range=["#ef4444", "#f59e0b", "#fb923c", "#22d3ee"],
    )
    x_enc = alt.X(
        "Disaster:N",
        sort=["Flood", "Earthquake", "Fire", "Storm"],
        axis=alt.Axis(title=None, labelColor="#E2E8F0", labelAngle=0),
    )
    y_enc = alt.Y(
        "Count:Q",
        scale=alt.Scale(zero=True),
        axis=alt.Axis(title=None, labelColor="#94A3B8", gridColor="rgba(148,163,184,0.16)"),
    )
    bars = (
        alt.Chart(df_stats)
        .mark_bar(size=22, opacity=0.35, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=x_enc,
            y=y_enc,
            color=alt.Color("Disaster:N", scale=color_scale, legend=None),
            tooltip=["Disaster", "Count"],
        )
    )
    trend_line = (
        alt.Chart(df_stats)
        .mark_line(color="#38BDF8", strokeWidth=2.2, interpolate="linear")
        .encode(x=x_enc, y=y_enc)
    )
    pointed_markers = (
        alt.Chart(df_stats)
        .mark_point(shape="diamond", size=130, filled=True, stroke="#FFFFFF", strokeWidth=1.5)
        .encode(
            x=x_enc,
            y=y_enc,
            color=alt.Color("Disaster:N", scale=color_scale, legend=None),
            tooltip=["Disaster", "Count"],
        )
    )
    count_labels = (
        alt.Chart(df_stats)
        .mark_text(dy=-13, fontSize=11, fontWeight="bold", color="#FFFFFF")
        .encode(x=x_enc, y=y_enc, text="Count:Q")
    )
    pointed_chart = (
        (bars + trend_line + pointed_markers + count_labels)
        .properties(height=168, background="transparent")
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(pointed_chart, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with b2:
    al = st.session_state.alloc_pct
    st.markdown(f"""
    <div class="sec-alloc">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <span style="font-weight:700; color:#FDE047;">📦 Resource Allocation</span>
            <span style="color:#FBBF24; font-size:0.76rem;">View Details →</span>
        </div>
        <div style="display:flex; align-items:center; gap:14px; padding:8px 0;">
            <div style="width:86px; height:86px; border-radius:50%; border:8px solid #FBBF24; display:flex; flex-direction:column; align-items:center; justify-content:center; flex-shrink:0;">
                <div style="font-size:1.15rem; font-weight:800; color:#FFFFFF;">{al['Available']}%</div>
                <div style="font-size:0.65rem; color:#FDE68A;">Allocated</div>
            </div>
            <div style="font-size:0.82rem; line-height:1.75; width:100%;">
                <div style="display:flex; justify-content:space-between;"><span><span style="color:#10b981;">●</span> Available</span><strong>{al['Available']}%</strong></div>
                <div style="display:flex; justify-content:space-between;"><span><span style="color:#f59e0b;">●</span> In Use</span><strong>{al['In Use']}%</strong></div>
                <div style="display:flex; justify-content:space-between;"><span><span style="color:#38bdf8;">●</span> Reserved</span><strong>{al['Reserved']}%</strong></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with b3:
    st.markdown('<div class="sec-timeline"><div style="font-weight:700; color:#E9D5FF; margin-bottom:8px;">🕒 Response Timeline</div>', unsafe_allow_html=True)
    for t_time, t_text, t_col in st.session_state.timeline_list:
        st.markdown(f"""
        <div style="font-size:0.79rem; margin-bottom:5px;">
            <span style="color:{t_col}; font-weight:700;">● {t_time}</span> &nbsp; <span style="color:#E2E8F0;">{t_text}</span>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("""
    <div class="slogan-box" style="margin-top:10px;">
        <div style="font-size:1.05rem; font-weight:800; color:#FFFFFF;">Together We Save Lives</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("💚 Save Lives (+25)", key="btn_save_lives_together"):
        log_lives_saved(25)
        st.rerun()
    st.markdown(
        f"<div style='text-align:center; color:#6EE7B7; font-size:0.84rem; font-weight:700; margin-top:6px;'>"
        f"💚 Total Lives Saved: {st.session_state.lives_saved:,}</div>",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)