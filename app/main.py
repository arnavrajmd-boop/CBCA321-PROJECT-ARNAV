import json
from pathlib import Path
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from core.git_analyzer import (
    analyze_repository,
    filter_by_developer,
    get_developer_list,
    get_developer_stats,
    get_day_of_week_activity,
    get_cumulative_growth,
    get_file_type_summary,
    get_commit_intent_breakdown,
    get_hourly_distribution,
    get_time_of_day_distribution,
    get_repository_health_metrics,
    get_contributor_awards,
    create_demo_repository,
)

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Developer Contribution Visualizer Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# Theme Definitions & Dynamic Palette Engine
# ---------------------------------------------------------
THEMES = {
    "🌌 Cyberpunk Neon": {
        "primary": "#06b6d4",
        "secondary": "#8b5cf6",
        "accent": "#10b981",
        "danger": "#f43f5e",
        "warning": "#f59e0b",
        "card_bg": "linear-gradient(135deg, rgba(15, 23, 42, 0.85) 0%, rgba(30, 41, 59, 0.85) 100%)",
        "card_border": "rgba(6, 182, 212, 0.25)",
        "card_glow": "0 6px 25px rgba(6, 182, 212, 0.15)",
        "plotly_scale": ["#06b6d4", "#8b5cf6", "#10b981", "#f59e0b", "#f43f5e", "#ec4899"],
        "chart_theme": "plotly_dark",
    },
    "🔥 Sunset Obsidian": {
        "primary": "#f97316",
        "secondary": "#eab308",
        "accent": "#10b981",
        "danger": "#ef4444",
        "warning": "#fbbf24",
        "card_bg": "linear-gradient(135deg, rgba(20, 16, 25, 0.88) 0%, rgba(35, 25, 45, 0.85) 100%)",
        "card_border": "rgba(249, 115, 22, 0.28)",
        "card_glow": "0 6px 25px rgba(249, 115, 22, 0.18)",
        "plotly_scale": ["#f97316", "#eab308", "#ec4899", "#8b5cf6", "#06b6d4", "#10b981"],
        "chart_theme": "plotly_dark",
    },
    "🌿 Matrix Emerald": {
        "primary": "#10b981",
        "secondary": "#14b8a6",
        "accent": "#3b82f6",
        "danger": "#ef4444",
        "warning": "#eab308",
        "card_bg": "linear-gradient(135deg, rgba(6, 30, 20, 0.88) 0%, rgba(13, 45, 30, 0.85) 100%)",
        "card_border": "rgba(16, 185, 129, 0.28)",
        "card_glow": "0 6px 25px rgba(16, 185, 129, 0.18)",
        "plotly_scale": ["#10b981", "#14b8a6", "#3b82f6", "#6ee7b7", "#f59e0b", "#06b6d4"],
        "chart_theme": "plotly_dark",
    },
    "⚡ Royal Sapphire": {
        "primary": "#38bdf8",
        "secondary": "#3b82f6",
        "accent": "#10b981",
        "danger": "#f43f5e",
        "warning": "#f59e0b",
        "card_bg": "linear-gradient(135deg, rgba(10, 25, 50, 0.88) 0%, rgba(15, 35, 70, 0.85) 100%)",
        "card_border": "rgba(56, 189, 248, 0.28)",
        "card_glow": "0 6px 25px rgba(56, 189, 248, 0.18)",
        "plotly_scale": ["#38bdf8", "#3b82f6", "#818cf8", "#10b981", "#f59e0b", "#f43f5e"],
        "chart_theme": "plotly_dark",
    },
}

# ---------------------------------------------------------
# Sidebar Controls & Theme Selector
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎨 Visual Theme Engine")
    selected_theme_name = st.selectbox(
        "Dashboard Palette",
        options=list(THEMES.keys()),
        index=0,
        help="Switch real-time color themes across cards, gradients, and Plotly charts.",
    )
    theme = THEMES[selected_theme_name]

    st.markdown("---")
    st.markdown("### ⚡ Repository Engine")
    
    DEFAULT_REPO_PATH = r"D:\CLOUD PRO\CBCA321-PROJECT-ARNAV"
    repo_path_input = st.text_input(
        "Local Git Repository Path",
        value=st.session_state.get("analyzed_path", DEFAULT_REPO_PATH),
        placeholder="e.g. D:\\CLOUD PRO\\CBCA321-PROJECT-ARNAV",
        help="Provide the path to any local Git repository directory.",
    )

    col_btn_a, col_btn_b = st.columns([2, 1])
    with col_btn_a:
        analyze_btn = st.button("🔍 Analyze Repo", type="primary", use_container_width=True)
    with col_btn_b:
        reset_btn = st.button("Reset", use_container_width=True)

    st.markdown("#### 🚀 Quick-Load Presets")
    col_preset1, col_preset2 = st.columns(2)
    with col_preset1:
        load_project_btn = st.button("📁 My Project", use_container_width=True, help="Load CBCA321-PROJECT-ARNAV")
    with col_preset2:
        load_demo_btn = st.button("✨ Team Demo", use_container_width=True, help="Generate a 4-developer showcase repository")

# ---------------------------------------------------------
# Inject Dynamic Themed CSS
# ---------------------------------------------------------
st.markdown(
    f"""
    <style>
    /* Metric Card Containers */
    .metric-card {{
        background: {theme['card_bg']};
        border: 1px solid {theme['card_border']};
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        box-shadow: {theme['card_glow']};
        margin-bottom: 0.8rem;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }}
    .metric-card:hover {{
        transform: translateY(-3px);
        border-color: {theme['primary']};
        box-shadow: 0 10px 30px {theme['card_border']};
    }}
    .metric-title {{
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #94a3b8;
        margin-bottom: 0.35rem;
    }}
    .metric-value {{
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: #f8fafc;
        line-height: 1.1;
    }}
    .metric-delta {{
        font-size: 0.84rem;
        margin-top: 0.45rem;
        font-weight: 600;
    }}

    /* Award Badge Cards */
    .award-card {{
        background: {theme['card_bg']};
        border: 1px solid {theme['card_border']};
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    }}

    /* Spotlight Banner */
    .spotlight-banner {{
        background: {theme['card_bg']};
        border-left: 4px solid {theme['primary']};
        border-radius: 10px;
        padding: 1rem 1.4rem;
        margin-bottom: 1.2rem;
        box-shadow: {theme['card_glow']};
    }}

    /* Tab bar styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px 8px 0px 0px;
        font-weight: 700;
        letter-spacing: 0.02em;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# State Management & Preset Actions
# ---------------------------------------------------------
if reset_btn:
    st.session_state.pop("result", None)
    st.session_state.pop("analyzed_path", None)
    st.session_state.pop("analysis_error", None)
    st.rerun()

if load_project_btn:
    if Path(DEFAULT_REPO_PATH).exists():
        try:
            st.session_state["result"] = analyze_repository(DEFAULT_REPO_PATH)
            st.session_state["analyzed_path"] = DEFAULT_REPO_PATH
            st.session_state["active_repo_type"] = "project"
            st.session_state.pop("analysis_error", None)
            st.rerun()
        except Exception as e:
            st.session_state["analysis_error"] = str(e)
    else:
        st.session_state["analysis_error"] = f"Path {DEFAULT_REPO_PATH} not found."

if load_demo_btn:
    with st.spinner("Generating 4-developer showcase repository..."):
        demo_path = create_demo_repository()
        try:
            st.session_state["result"] = analyze_repository(demo_path)
            st.session_state["analyzed_path"] = demo_path
            st.session_state["active_repo_type"] = "demo"
            st.session_state.pop("analysis_error", None)
            st.rerun()
        except Exception as e:
            st.session_state["analysis_error"] = str(e)

if analyze_btn:
    if not repo_path_input or not repo_path_input.strip():
        st.session_state["analysis_error"] = "Please enter a valid Git repository directory path."
        st.session_state.pop("result", None)
    else:
        try:
            clean_path = repo_path_input.strip()
            st.session_state["result"] = analyze_repository(clean_path)
            st.session_state["analyzed_path"] = clean_path
            st.session_state["active_repo_type"] = "custom"
            st.session_state.pop("analysis_error", None)
        except ValueError as exc:
            st.session_state["analysis_error"] = str(exc)
            st.session_state.pop("result", None)
        except Exception as exc:
            st.session_state["analysis_error"] = f"Unexpected error while analyzing repository: {exc}"
            st.session_state.pop("result", None)

# Auto-load on initial cold-start
if "result" not in st.session_state and Path(DEFAULT_REPO_PATH).exists():
    try:
        st.session_state["result"] = analyze_repository(DEFAULT_REPO_PATH)
        st.session_state["analyzed_path"] = DEFAULT_REPO_PATH
        st.session_state["active_repo_type"] = "project"
    except Exception:
        pass

if st.session_state.get("analysis_error"):
    st.error(f"❌ {st.session_state['analysis_error']}")

raw_result = st.session_state.get("result")

if raw_result is None:
    st.info("👋 Enter a local Git repository path in the sidebar and click **Analyze Repo**, or click **✨ Team Demo**.")
    st.stop()

if raw_result.commits.empty:
    st.warning("⚠️ The repository is valid, but contains no commits to analyze yet.")
    st.stop()

# ---------------------------------------------------------
# Sidebar Contributor & Date Range Filter
# ---------------------------------------------------------
all_devs = get_developer_list(raw_result)
filter_options = ["All developers"] + all_devs

with st.sidebar:
    st.markdown("---")
    st.markdown("#### 👤 Contributor Filter")
    selected_developer = st.selectbox(
        "Focus on Contributor",
        options=filter_options,
        index=0,
        help="Select any contributor to dynamically filter all metrics, charts, and tables.",
    )
    
    st.markdown("#### 📅 Time Horizon")
    time_horizon = st.radio(
        "Date Window",
        options=["All Time", "Last 30 Days", "Last 7 Days"],
        horizontal=True,
    )

    st.markdown("---")
    st.markdown("#### 📋 Active Repo Stats")
    active_path = st.session_state.get("analyzed_path", "")
    badge_label = "Demo Showcase" if st.session_state.get("active_repo_type") == "demo" else "Local Repository"
    st.caption(f"📁 **Source:** `{Path(active_path).name}` ({badge_label})")
    st.caption(f"👥 **Contributors:** `{len(all_devs)}`")
    st.caption(f"📦 **Commits:** `{len(raw_result.commits):,}`")

# ---------------------------------------------------------
# Data Filtering Engine
# ---------------------------------------------------------
is_filtered = (selected_developer != "All developers")
filtered_result = filter_by_developer(raw_result, selected_developer)

if time_horizon != "All Time" and not filtered_result.commits.empty:
    max_d = filtered_result.commits["date"].max()
    days_to_sub = 30 if time_horizon == "Last 30 Days" else 7
    cutoff = max_d - pd.Timedelta(days=days_to_sub)
    filtered_commits = filtered_result.commits[filtered_result.commits["date"] >= cutoff]
    if not filtered_commits.empty:
        filtered_result.commits = filtered_commits
        filtered_result.developer_summary = filtered_commits.groupby("author", as_index=False).agg(
            commits=("commit", "count"),
            files_changed=("files_changed", "sum"),
            additions=("additions", "sum"),
            deletions=("deletions", "sum"),
        ).sort_values(["commits", "additions"], ascending=False)
        filtered_result.activity = filtered_commits.groupby("date", as_index=False).agg(
            commits=("commit", "count"),
            additions=("additions", "sum"),
            deletions=("deletions", "sum"),
        ).sort_values("date")

stats = get_developer_stats(raw_result, selected_developer)
total_repo_commits = len(raw_result.commits)
total_repo_additions = int(raw_result.commits["additions"].sum())
total_repo_deletions = int(raw_result.commits["deletions"].sum())
health_metrics = get_repository_health_metrics(raw_result)

# ---------------------------------------------------------
# Main Dashboard Header & Contributor Spotlight
# ---------------------------------------------------------
col_head_left, col_head_right = st.columns([3, 1])

with col_head_left:
    st.title("⚡ Developer Contribution Visualizer Pro")
    st.caption(f"CBCA321 Project #6 • Repository: `{active_path}` • Theme: **{selected_theme_name}**")

with col_head_right:
    # Repository Health Gauge / Score
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=health_metrics["score"],
        title={"text": "Repo Health Index", "font": {"size": 13, "color": "#94a3b8"}},
        number={"suffix": "%", "font": {"size": 22, "color": theme["primary"]}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#64748b"},
            "bar": {"color": theme["primary"]},
            "bgcolor": "rgba(255,255,255,0.05)",
            "borderwidth": 1,
            "bordercolor": "rgba(255,255,255,0.1)",
            "steps": [
                {"range": [0, 50], "color": "rgba(244, 63, 94, 0.2)"},
                {"range": [50, 80], "color": "rgba(245, 158, 11, 0.2)"},
                {"range": [80, 100], "color": "rgba(16, 185, 129, 0.2)"},
            ],
        }
    ))
    fig_gauge.update_layout(
        height=130,
        margin=dict(l=10, r=10, t=25, b=5),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

if is_filtered:
    share_pct = (stats["commits"] / total_repo_commits * 100) if total_repo_commits > 0 else 0
    st.markdown(
        f"""
        <div class="spotlight-banner">
            <span style="font-size: 1.15rem; font-weight: 700; color: {theme['primary']};">👤 Contributor Spotlight: {selected_developer}</span><br>
            <span style="font-size: 0.92rem; color: #cbd5e1;">
                Responsible for <b>{stats['commits']}</b> of <b>{total_repo_commits}</b> commits (<b>{share_pct:.1f}%</b> repository share) 
                across <b>{stats['active_days']}</b> active day(s). Active from <b>{stats['first_commit_date']}</b> to <b>{stats['last_commit_date']}</b>.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f"""
        <div class="spotlight-banner">
            <span style="font-size: 1.15rem; font-weight: 700; color: {theme['primary']};">🌐 Team-Wide Velocity Overview</span><br>
            <span style="font-size: 0.92rem; color: #cbd5e1;">
                Tracking <b>{len(all_devs)}</b> contributor(s) across <b>{total_repo_commits:,}</b> total commits, 
                <b>+{total_repo_additions:,}</b> lines added, and <b>-{total_repo_deletions:,}</b> lines deleted.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# Top KPI Metric Cards (Sleek Gradient Ribbon)
# ---------------------------------------------------------
col_m1, col_m2, col_m3, col_m4 = st.columns(4)

with col_m1:
    delta_str = f"🎯 {stats['commits']/total_repo_commits*100:.1f}% of repo" if is_filtered else f"👥 {len(all_devs)} authors"
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">Total Commits</div>
            <div class="metric-value">{stats['commits']:,}</div>
            <div class="metric-delta" style="color: {theme['primary']};">{delta_str}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_m2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">Lines Added</div>
            <div class="metric-value" style="color: #10b981;">+{stats['additions']:,}</div>
            <div class="metric-delta" style="color: #10b981;">🟢 Net: {stats['net_lines']:+,} lines</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_m3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">Lines Deleted</div>
            <div class="metric-value" style="color: #f43f5e;">-{stats['deletions']:,}</div>
            <div class="metric-delta" style="color: #f43f5e;">🔴 Churn: {stats['deletions']/(stats['additions']+1):.1%}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_m4:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">Files Changed</div>
            <div class="metric-value">{stats['files_changed']:,}</div>
            <div class="metric-delta" style="color: {theme['secondary']};">📅 {stats['active_days']} active day(s)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 5 Multi-Feature Analytics Tabs
# ---------------------------------------------------------
tab_overview, tab_velocity, tab_deepdive, tab_intent, tab_explorer = st.tabs([
    "📊 Executive Overview",
    "📈 Velocity & Rhythms",
    "👤 Contributor Deep-Dive",
    "🏷️ Intent & Code Health",
    "📜 Commit Explorer & Export",
])

# =========================================================
# TAB 1: EXECUTIVE OVERVIEW
# =========================================================
with tab_overview:
    col_chart_1, col_chart_2 = st.columns([3, 2])

    with col_chart_1:
        st.subheader("📊 Commits by Contributor")
        fig_bar = px.bar(
            raw_result.developer_summary,
            x="author",
            y="commits",
            text="commits",
            color="commits",
            color_continuous_scale=[[0, theme["secondary"]], [1, theme["primary"]]],
            labels={"author": "Contributor", "commits": "Total Commits"},
        )
        fig_bar.update_traces(textposition="outside", marker_line_color="rgba(255,255,255,0.2)", marker_line_width=1)
        fig_bar.update_layout(
            xaxis_tickangle=-25,
            height=370,
            margin=dict(l=20, r=20, t=30, b=30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_chart_2:
        st.subheader("🥧 Contribution Share")
        fig_donut = px.pie(
            raw_result.developer_summary,
            names="author",
            values="commits",
            hole=0.52,
            color_discrete_sequence=theme["plotly_scale"],
        )
        fig_donut.update_traces(textposition="inside", textinfo="percent+label", marker=dict(line=dict(color="#0f172a", width=2)))
        fig_donut.update_layout(
            height=370,
            margin=dict(l=10, r=10, t=30, b=10),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    st.markdown("---")
    
    col_grow, col_scatter = st.columns([3, 2])
    with col_grow:
        st.subheader("📈 Cumulative Codebase Growth (Net Lines Over Time)")
        cum_growth_df = get_cumulative_growth(filtered_result)
        if not cum_growth_df.empty:
            fig_area = go.Figure()
            fig_area.add_trace(go.Scatter(
                x=cum_growth_df["date"],
                y=cum_growth_df["cumulative_net_lines"],
                mode="lines",
                fill="tozeroy",
                name="Net Code Size (LOC)",
                line=dict(color=theme["primary"], width=2.8),
                fillcolor=f"rgba{tuple(list(int(theme['primary'].lstrip('#')[i:i+2], 16) for i in (0, 2, 4)) + [0.18])}",
            ))
            fig_area.add_trace(go.Scatter(
                x=cum_growth_df["date"],
                y=cum_growth_df["cumulative_commits"],
                mode="lines+markers",
                name="Cumulative Commits",
                yaxis="y2",
                line=dict(color=theme["warning"], width=2, dash="dot"),
            ))
            fig_area.update_layout(
                height=360,
                margin=dict(l=20, r=20, t=30, b=20),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(title="Net Lines of Code"),
                yaxis2=dict(title="Cumulative Commits", overlaying="y", side="right"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_area, use_container_width=True)
        else:
            st.info("No cumulative data points available.")

    with col_scatter:
        st.subheader("🫧 Contributor Impact Matrix")
        st.caption("Commits vs Additions (Bubble size = Files modified)")
        fig_scatter = px.scatter(
            raw_result.developer_summary,
            x="commits",
            y="additions",
            size="files_changed",
            color="author",
            hover_name="author",
            color_discrete_sequence=theme["plotly_scale"],
            size_max=35,
            labels={"commits": "Commits", "additions": "Lines Inserted"},
        )
        fig_scatter.update_layout(
            height=360,
            margin=dict(l=20, r=20, t=30, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

# =========================================================
# TAB 2: VELOCITY & RHYTHMS
# =========================================================
with tab_velocity:
    st.subheader(f"📅 Activity Timeline {'— ' + selected_developer if is_filtered else ''}")
    if filtered_result.activity.empty:
        st.info("No activity recorded in the selected timeframe.")
    else:
        fig_activity = px.line(
            filtered_result.activity,
            x="date",
            y=["commits", "additions", "deletions"],
            markers=True,
            labels={"value": "Count", "variable": "Metric", "date": "Commit Date"},
            color_discrete_map={
                "commits": theme["warning"],
                "additions": "#10b981",
                "deletions": "#f43f5e",
            },
        )
        fig_activity.update_layout(
            height=370,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_activity, use_container_width=True)

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        st.subheader("🗓️ Day-of-Week Commit Pattern")
        dow_df = get_day_of_week_activity(filtered_result)
        fig_dow = px.bar(
            dow_df,
            x="day",
            y="commits",
            text="commits",
            color="commits",
            color_continuous_scale=[[0, theme["secondary"]], [1, theme["primary"]]],
            labels={"day": "Day of the Week", "commits": "Commits"},
        )
        fig_dow.update_traces(textposition="outside")
        fig_dow.update_layout(
            height=320,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_dow, use_container_width=True)

    with col_v2:
        st.subheader("⏱️ 24-Hour Working Rhythm")
        hourly_df = get_hourly_distribution(filtered_result)
        fig_hour = px.bar(
            hourly_df,
            x="hour",
            y="commits",
            color="commits",
            color_continuous_scale=[[0, theme["secondary"]], [1, theme["primary"]]],
            labels={"hour": "Hour of Day (0–23h)", "commits": "Commits"},
        )
        fig_hour.update_layout(
            height=320,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            xaxis=dict(tickmode="linear", tick0=0, dtick=3),
        )
        st.plotly_chart(fig_hour, use_container_width=True)

    st.markdown("---")
    st.subheader("🌅 Time-of-Day Cadence Breakdown")
    tod_df = get_time_of_day_distribution(filtered_result)
    col_t1, col_t2, col_t3, col_t4 = st.columns(4)
    cols = [col_t1, col_t2, col_t3, col_t4]
    for idx, row in tod_df.iterrows():
        with cols[idx]:
            st.markdown(
                f"""
                <div class="award-card" style="text-align: center;">
                    <div style="font-size: 0.85rem; color: #94a3b8; font-weight: 600;">{row['period']}</div>
                    <div style="font-size: 1.8rem; font-weight: 800; color: {theme['primary']};">{row['commits']}</div>
                    <div style="font-size: 0.78rem; color: #cbd5e1;">commits recorded</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# =========================================================
# TAB 3: CONTRIBUTOR DEEP-DIVE & AWARDS
# =========================================================
with tab_deepdive:
    st.subheader(f"🔍 Contributor Deep-Dive: {selected_developer}")
    
    col_dd1, col_dd2 = st.columns([2, 3])
    with col_dd1:
        st.markdown(
            f"""
            <div style="background: {theme['card_bg']}; border: 1px solid {theme['card_border']}; border-radius: 14px; padding: 1.5rem; box-shadow: {theme['card_glow']};">
                <h3 style="margin-top:0; color:{theme['primary']};">👤 {selected_developer}</h3>
                <p style="color:#94a3b8; font-size: 0.88rem;">Identity verified from Git metadata</p>
                <hr style="border-color: rgba(255,255,255,0.1);">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span style="color:#94a3b8;">Total Commits:</span>
                    <span style="font-weight: 700; color:#f8fafc;">{stats['commits']:,}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span style="color:#94a3b8;">Lines Inserted:</span>
                    <span style="font-weight: 700; color:#10b981;">+{stats['additions']:,}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span style="color:#94a3b8;">Lines Deleted:</span>
                    <span style="font-weight: 700; color:#f43f5e;">-{stats['deletions']:,}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span style="color:#94a3b8;">Net Impact:</span>
                    <span style="font-weight: 700; color:{theme['primary']};">{stats['net_lines']:+,} lines</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span style="color:#94a3b8;">Files Impacted:</span>
                    <span style="font-weight: 700; color:#f8fafc;">{stats['files_changed']:,}</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="color:#94a3b8;">Active Span:</span>
                    <span style="font-weight: 600; color:#f8fafc; font-size: 0.82rem;">{stats['first_commit_date']} to {stats['last_commit_date']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_dd2:
        st.subheader("⚖️ Code Impact: Insertions vs Deletions")
        df_impact = pd.DataFrame({
            "Metric": ["Lines Added", "Lines Deleted"],
            "Lines": [stats["additions"], stats["deletions"]],
        })
        fig_impact = px.bar(
            df_impact,
            x="Metric",
            y="Lines",
            text="Lines",
            color="Metric",
            color_discrete_map={"Lines Added": "#10b981", "Lines Deleted": "#f43f5e"},
        )
        fig_impact.update_traces(textposition="outside", marker_line_color="rgba(255,255,255,0.2)", marker_line_width=1)
        fig_impact.update_layout(
            height=320,
            showlegend=False,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_impact, use_container_width=True)

    st.markdown("---")
    st.subheader("🏆 Contributor Superlatives & Recognition Badges")
    awards = get_contributor_awards(raw_result)
    col_aw1, col_aw2, col_aw3, col_aw4 = st.columns(4)
    aw_cols = [col_aw1, col_aw2, col_aw3, col_aw4]
    for idx, aw in enumerate(awards):
        with aw_cols[idx % 4]:
            st.markdown(
                f"""
                <div class="award-card">
                    <div style="font-size: 1.6rem; margin-bottom: 0.2rem;">{aw['icon']}</div>
                    <div style="font-weight: 700; color: {theme['primary']}; font-size: 0.95rem;">{aw['title']}</div>
                    <div style="font-size: 1.1rem; font-weight: 800; color: #f8fafc; margin: 0.2rem 0;">{aw['recipient']}</div>
                    <div style="font-size: 0.85rem; color: #10b981; font-weight: 600;">{aw['metric']}</div>
                    <div style="font-size: 0.78rem; color: #94a3b8; margin-top: 0.3rem;">{aw['description']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.subheader("📋 Contributor Ranking Leaderboard")
    leaderboard_df = raw_result.developer_summary.copy()
    leaderboard_df["rank"] = range(1, len(leaderboard_df) + 1)
    leaderboard_df["share"] = (leaderboard_df["commits"] / total_repo_commits * 100).round(1).astype(str) + "%"
    leaderboard_df["net_lines"] = leaderboard_df["additions"] - leaderboard_df["deletions"]
    leaderboard_df = leaderboard_df[["rank", "author", "commits", "share", "files_changed", "additions", "deletions", "net_lines"]]
    leaderboard_df.columns = ["Rank", "Contributor", "Commits", "Commit Share", "Files Changed", "Lines Added", "Lines Deleted", "Net Lines"]
    st.dataframe(leaderboard_df, use_container_width=True, hide_index=True)

# =========================================================
# TAB 4: INTENT & CODE HEALTH
# =========================================================
with tab_intent:
    col_in1, col_in2 = st.columns(2)
    with col_in1:
        st.subheader("🏷️ Conventional Commits Intent Breakdown")
        intent_df = get_commit_intent_breakdown(filtered_result)
        if not intent_df.empty:
            fig_intent = px.pie(
                intent_df,
                names="intent",
                values="count",
                hole=0.48,
                color_discrete_sequence=theme["plotly_scale"],
            )
            fig_intent.update_traces(textposition="inside", textinfo="percent+label")
            fig_intent.update_layout(height=340, margin=dict(l=10, r=10, t=20, b=10), showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_intent, use_container_width=True)
        else:
            st.info("No commit message tags found.")

    with col_in2:
        st.subheader("📁 File Extension & Language Breakdown")
        active_repo_for_files = st.session_state.get("analyzed_path", DEFAULT_REPO_PATH)
        file_type_df = get_file_type_summary(active_repo_for_files)
        if not file_type_df.empty:
            fig_files = px.bar(
                file_type_df,
                x="extension",
                y="files_count",
                text="files_count",
                color="files_count",
                color_continuous_scale=[[0, theme["secondary"]], [1, theme["primary"]]],
                labels={"extension": "File Extension", "files_count": "Files Modified"},
            )
            fig_files.update_traces(textposition="outside")
            fig_files.update_layout(height=340, coloraxis_showscale=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_files, use_container_width=True)
        else:
            st.info("No file type stats available.")

    st.markdown("---")
    st.subheader("📑 Detailed File Impact Table")
    if not file_type_df.empty:
        display_file_df = file_type_df.copy()
        display_file_df.columns = ["File Extension", "Times Modified", "Lines Inserted", "Lines Deleted", "Net Lines"]
        st.dataframe(display_file_df, use_container_width=True, hide_index=True)

# =========================================================
# TAB 5: COMMIT EXPLORER & EXPORT
# =========================================================
with tab_explorer:
    st.subheader("📜 Interactive Commit Log & Intelligence")
    
    col_search, col_count = st.columns([3, 1])
    with col_search:
        search_query = st.text_input("🔍 Search Commits by Message, SHA, or Author", placeholder="e.g. feat, docs, 14c390e...")
    with col_count:
        st.metric("Total Commits", len(filtered_result.commits))

    display_commits = filtered_result.commits.copy().sort_values("date", ascending=False)
    if search_query:
        query = search_query.strip().lower()
        display_commits = display_commits[
            display_commits["message"].str.lower().str.contains(query) |
            display_commits["commit"].str.lower().str.contains(query) |
            display_commits["author"].str.lower().str.contains(query)
        ]

    # Format date and time
    if pd.api.types.is_datetime64_any_dtype(display_commits["date"]):
        display_commits["date"] = display_commits["date"].dt.strftime("%Y-%m-%d")

    display_cols = ["commit", "author", "date", "time", "message", "files_changed", "additions", "deletions"]
    available_cols = [c for c in display_cols if c in display_commits.columns]
    table_commits = display_commits[available_cols].copy()
    col_rename = {
        "commit": "Commit SHA",
        "author": "Author",
        "date": "Date",
        "time": "Time",
        "message": "Commit Message",
        "files_changed": "Files Changed",
        "additions": "Lines Added",
        "deletions": "Lines Deleted",
    }
    table_commits.rename(columns=col_rename, inplace=True)
    st.dataframe(table_commits, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("🔍 Single Commit Deep Inspector")
    commit_sha_list = filtered_result.commits["commit"].tolist()
    if commit_sha_list:
        selected_sha = st.selectbox("Inspect Commit Details", commit_sha_list)
        chosen_commit = filtered_result.commits[filtered_result.commits["commit"] == selected_sha].iloc[0]
        
        st.markdown(
            f"""
            <div class="award-card">
                <span style="font-size: 1.1rem; font-weight: 700; color: {theme['primary']};">Commit {chosen_commit['commit']}</span>
                <span style="color: #94a3b8; font-size: 0.9rem;"> • {chosen_commit['date']} at {chosen_commit.get('time', 'N/A')}</span><br>
                <div style="font-size: 1rem; color: #f8fafc; margin-top: 0.4rem;"><b>Message:</b> {chosen_commit['message']}</div>
                <div style="font-size: 0.88rem; color: #cbd5e1; margin-top: 0.3rem;">
                    <b>Author:</b> {chosen_commit['author']} | 
                    <b>Files Modified:</b> {chosen_commit['files_changed']} | 
                    <b>Insertions:</b> <span style="color:#10b981;">+{chosen_commit['additions']}</span> | 
                    <b>Deletions:</b> <span style="color:#f43f5e;">-{chosen_commit['deletions']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.subheader("📥 Export Visualizer Data")
    col_exp1, col_exp2, col_exp3 = st.columns(3)

    with col_exp1:
        csv_summary = raw_result.developer_summary.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📊 Download Contributor Summary (CSV)",
            data=csv_summary,
            file_name="developer_contribution_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col_exp2:
        csv_commits = filtered_result.commits.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📜 Download Commit Log (CSV)",
            data=csv_commits,
            file_name="commit_history_log.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col_exp3:
        json_export = {
            "repository": active_path,
            "theme": selected_theme_name,
            "health_score": health_metrics["score"],
            "total_commits": total_repo_commits,
            "total_additions": total_repo_additions,
            "total_deletions": total_repo_deletions,
            "contributors": all_devs,
            "developer_stats": stats,
        }
        st.download_button(
            label="📦 Export Analytics JSON",
            data=json.dumps(json_export, indent=2),
            file_name="repository_analytics.json",
            mime="application/json",
            use_container_width=True,
        )
