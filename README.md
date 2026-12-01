# Developer Contribution Visualizer Pro

**CBCA321 Project #6**  
**Student:** Arnav Rajput  
**Enrollment:** S24BCAU0194  

---

## Overview

The **Developer Contribution Visualizer Pro** is an executive-grade Git intelligence and developer analytics dashboard built with Python, Streamlit, and Plotly. It transforms raw local Git commit histories into visual team velocity metrics, contributor rankings, code churn analysis, and repository health diagnostics.

---

## 🎨 Theme Customization Engine

The visualizer includes a real-time **Visual Theme Engine** in the sidebar that dynamically adapts all card containers, glowing borders, typography, and Plotly chart color scales:

1. **🌌 Cyberpunk Neon (Default)**: Deep obsidian background with electric cyan (`#06b6d4`), violet (`#8b5cf6`), and neon emerald accents.
2. **🔥 Sunset Obsidian**: Dark volcanic palette with vibrant sunset orange (`#f97316`) and golden amber (`#eab308`).
3. **🌿 Matrix Emerald**: Deep forest slate with jade emerald (`#10b981`), mint teal, and matrix highlights.
4. **⚡ Royal Sapphire**: Midnight blue glassmorphism with royal sapphire (`#2563eb`) and arctic blue (`#38bdf8`).

---

## 🚀 Key Features & Visual Capabilities

### 1. Zero-Friction Instant Startup & Auto-Loading
- **Instant Initialization**: Automatically detects and loads your project repository (`D:\CLOUD PRO\CBCA321-PROJECT-ARNAV`) on launch.
- **`📁 My Project` Preset**: One-click reload of your local repository.
- **`✨ Team Demo` Preset**: Instantly provisions a realistic **4-developer, 16-commit multi-contributor showcase** across multiple modules for viva presentations.

---

### 2. 🛡️ Repository Health & Hygiene Index
- Real-time **Plotly Gauge Meter (0–100%)** scoring code churn stability, commit consistency, and documentation coverage with clear health verdicts (e.g. *Exceptional Health*, *Production Grade*).

---

### 3. 💎 Executive Glassmorphic Metric Ribbon
Four cards with subtle gradients and delta indicators:
- **Total Commits**: Formatted count + percentage share of the repository.
- **Lines Added**: Formatted insertions (`+1,403`) + Net codebase growth (`+1,176 lines`).
- **Lines Deleted**: Code churn indicator (`-227`).
- **Files Changed**: Distinct files modified + active working days count.

---

### 4. 🗂️ 5-Tab Interactive Analytics Workspace

#### Tab 1: 📊 Executive Overview
- **Commits by Contributor**: Interactive bar chart with theme-based gradient coloring and data labels.
- **Contribution Share (Donut Chart)**: Plotly donut chart highlighting each author's proportion of total commits.
- **Cumulative Codebase Growth (Area Chart)**: Tracks net lines of code and cumulative commit velocity over time.
- **🫧 Contributor Impact Scatter Matrix**: Bubble plot comparing Commits (X) vs Lines Added (Y), with bubble size representing Files Modified.

#### Tab 2: 📈 Velocity & Rhythms
- **Activity Timeline**: Interactive multi-line graph plotting commits, insertions, and deletions with zoomable date sliders.
- **🗓️ Day-of-Week Commit Pattern**: Monday–Sunday commit frequency histogram.
- **⏱️ 24-Hour Working Rhythm**: Hourly commit distribution bar chart (0h to 23h).
- **🌅 Time-of-Day Cadence**: Morning (6am–12pm), Afternoon (12pm–6pm), Evening (6pm–12am), and Night Owl breakdown.

#### Tab 3: 👤 Contributor Deep-Dive & Awards
- **Contributor Profile Card**: Displays contributor name, commit share percentage, net lines, and active date span.
- **Code Impact (Insertions vs Deletions)**: Comparative high-contrast bar chart (`#10b981` green vs `#f43f5e` red).
- **🏆 Contributor Superlatives & Recognition Badges**:
  - 🥇 *Commit Leader (MVP)*
  - 🚀 *Heavy Lifter* (most code lines written)
  - 🧹 *Refactor Champion* (most deletions/cleanup)
  - 🌟 *Net Code Contributor* (highest positive codebase expansion)
- **Contributor Ranking Leaderboard**: Ranked table with rank badges, commit share, files modified, additions, deletions, and net lines.

#### Tab 4: 🏷️ Intent & Code Health
- **🏷️ Conventional Commits Intent Breakdown**: Donut chart classifying commits by intent (`feat`, `fix`, `docs`, `refactor`, `test`, `style`, `chore`).
- **📁 File Type / Extension Distribution**: Bar chart displaying files modified and code churn by extension (`.py`, `.md`, `.txt`, `.pdf`, `.json`).
- **Detailed File Impact Table**: Lines added, deleted, and net change per format.

#### Tab 5: 📜 Commit Explorer & Export
- **Live Search**: Instant keyword search by commit message, author, or SHA.
- **Single Commit Deep Inspector**: Select any commit SHA to inspect its timestamp, full message, files modified, and churn.
- **1-Click Data Exporters**:
  - 📥 **Export Contributor Summary (CSV)**
  - 📥 **Export Commit History Log (CSV)**
  - 📥 **Export Analytics JSON**: Structured JSON containing repository statistics and health scores.

---

## Project Structure

```text
Developer_Contribution_Visualizer/
├── app/
│   └── main.py                   # Streamlit Pro UI: themes, glassmorphic cards, charts, tabs, filters, and export
├── core/
│   ├── __init__.py               # Package initializer
│   └── git_analyzer.py           # Git extraction engine: validation, aggregation, velocity, intent parser, health index, demo generator
├── output/
│   ├── LLM-interaction/         # LLM interaction archive (evidence of genuine project progression)
│   │   ├── interaction-01.md
│   │   ├── interaction-02.md
│   │   ├── interaction-03.md
│   │   ├── interaction-04.md
│   │   └── interaction-05.md
│   └── Project assessment-2 Deliverable-1.pdf
├── tests/
│   └── test_git_analyzer.py      # Automated unit tests covering all core analysis functions
├── .gitignore                    # Python, virtualenv, and IDE ignore rules
├── Assessment-2.md               # Deliverable specifications
├── README.md                     # Complete project documentation
└── requirements.txt              # Project dependencies
```

---

## How to Run the Application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

Open your browser at [http://localhost:8501](http://localhost:8501).

---

## How to Run the Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Test Suite Results:
```text
============================= 9 passed in 37.70s ==============================
```
