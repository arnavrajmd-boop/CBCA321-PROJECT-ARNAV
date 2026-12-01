import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List, Dict, Any

import pandas as pd
from git import Repo, Actor, InvalidGitRepositoryError, NoSuchPathError, GitCommandError


@dataclass
class AnalysisResult:
    developer_summary: pd.DataFrame
    activity: pd.DataFrame
    commits: pd.DataFrame


def validate_repository(repo_path: str) -> bool:
    """
    Checks if the provided path is a valid and readable Git repository.
    Returns False for empty strings, non-directories, or invalid git directories.
    """
    if not repo_path or not str(repo_path).strip():
        return False
    path = Path(repo_path).expanduser()
    if not path.exists() or not path.is_dir():
        return False
    try:
        Repo(path)
        return True
    except (InvalidGitRepositoryError, NoSuchPathError):
        return False
    except Exception:
        return False


def analyze_repository(repo_path: str, max_commits: int = 5000) -> AnalysisResult:
    """
    Analyzes commit history for a local Git repository.
    Extracts author metrics, activity over time, timestamps, and commit details.
    Handles empty repositories or branch heads without crashing.
    """
    if not repo_path or not str(repo_path).strip():
        raise ValueError("Please provide a valid repository path.")

    path = Path(repo_path).expanduser()
    if not path.exists() or not path.is_dir():
        raise ValueError(f"The path '{repo_path}' does not exist or is not a directory.")

    try:
        repo = Repo(path)
    except (InvalidGitRepositoryError, NoSuchPathError) as exc:
        raise ValueError("The supplied path is not a readable Git repository.") from exc

    empty_result = AnalysisResult(
        developer_summary=pd.DataFrame(columns=["author", "commits", "files_changed", "additions", "deletions"]),
        activity=pd.DataFrame(columns=["date", "commits", "additions", "deletions"]),
        commits=pd.DataFrame(columns=["commit", "author", "date", "message", "files_changed", "additions", "deletions", "time", "hour", "day_name"]),
    )

    try:
        if not repo.head.is_valid() or not repo.heads:
            return empty_result
    except Exception:
        return empty_result

    rows = []
    try:
        for commit in repo.iter_commits(max_count=max_commits):
            total = commit.stats.total
            c_dt = commit.committed_datetime
            rows.append({
                "commit": commit.hexsha[:8],
                "author": commit.author.name or "Unknown",
                "date": c_dt.date(),
                "time": c_dt.strftime("%H:%M:%S"),
                "hour": c_dt.hour,
                "day_name": c_dt.strftime("%A"),
                "message": commit.message.strip().splitlines()[0] if commit.message else "",
                "files_changed": len(commit.stats.files),
                "additions": int(total.get("insertions", 0)),
                "deletions": int(total.get("deletions", 0)),
            })
    except (ValueError, GitCommandError):
        return empty_result

    columns = ["commit", "author", "date", "time", "hour", "day_name", "message", "files_changed", "additions", "deletions"]
    commits = pd.DataFrame(rows, columns=columns)

    if commits.empty:
        return empty_result

    commits["date"] = pd.to_datetime(commits["date"])

    summary = commits.groupby("author", as_index=False).agg(
        commits=("commit", "count"),
        files_changed=("files_changed", "sum"),
        additions=("additions", "sum"),
        deletions=("deletions", "sum"),
    ).sort_values(["commits", "additions"], ascending=False)

    activity = commits.groupby("date", as_index=False).agg(
        commits=("commit", "count"),
        additions=("additions", "sum"),
        deletions=("deletions", "sum"),
    ).sort_values("date")

    return AnalysisResult(developer_summary=summary, activity=activity, commits=commits)


def filter_by_developer(result: AnalysisResult, developer: str) -> AnalysisResult:
    """
    Filters analysis results for a specific developer.
    When developer is 'All developers' or empty, returns the original result.
    """
    if not developer or developer == "All developers":
        return result

    clean_developer = developer.strip()
    commits = result.commits[result.commits["author"] == clean_developer].copy()
    if commits.empty:
        return AnalysisResult(
            developer_summary=pd.DataFrame(columns=["author", "commits", "files_changed", "additions", "deletions"]),
            activity=pd.DataFrame(columns=["date", "commits", "additions", "deletions"]),
            commits=commits,
        )

    summary = commits.groupby("author", as_index=False).agg(
        commits=("commit", "count"),
        files_changed=("files_changed", "sum"),
        additions=("additions", "sum"),
        deletions=("deletions", "sum"),
    ).sort_values(["commits", "additions"], ascending=False)

    activity = commits.groupby("date", as_index=False).agg(
        commits=("commit", "count"),
        additions=("additions", "sum"),
        deletions=("deletions", "sum"),
    ).sort_values("date")

    return AnalysisResult(developer_summary=summary, activity=activity, commits=commits)


def get_developer_list(result: AnalysisResult) -> list[str]:
    """
    Returns a sorted list of unique contributor names in the repository.
    """
    if result.commits.empty or "author" not in result.commits.columns:
        return []
    return sorted(result.commits["author"].dropna().unique().tolist())


def get_developer_stats(result: AnalysisResult, developer: Optional[str] = None) -> dict:
    """
    Calculates detailed contribution metrics for a specific developer or all developers.
    Returns total commits, additions, deletions, changed files, net lines, and active days.
    """
    if developer and developer != "All developers":
        df_commits = result.commits[result.commits["author"] == developer.strip()]
        author_name = developer.strip()
    else:
        df_commits = result.commits
        author_name = "All developers"

    if df_commits.empty:
        return {
            "author": author_name,
            "commits": 0,
            "additions": 0,
            "deletions": 0,
            "files_changed": 0,
            "net_lines": 0,
            "active_days": 0,
            "first_commit_date": "N/A",
            "last_commit_date": "N/A",
        }

    additions = int(df_commits["additions"].sum())
    deletions = int(df_commits["deletions"].sum())

    min_date = df_commits["date"].min()
    max_date = df_commits["date"].max()

    first_date_str = str(min_date.date()) if hasattr(min_date, "date") else str(min_date)
    last_date_str = str(max_date.date()) if hasattr(max_date, "date") else str(max_date)

    return {
        "author": author_name,
        "commits": int(len(df_commits)),
        "additions": additions,
        "deletions": deletions,
        "files_changed": int(df_commits["files_changed"].sum()),
        "net_lines": additions - deletions,
        "active_days": int(df_commits["date"].nunique()),
        "first_commit_date": first_date_str,
        "last_commit_date": last_date_str,
    }


def get_day_of_week_activity(result: AnalysisResult) -> pd.DataFrame:
    """
    Aggregates commits and code changes across days of the week (Monday to Sunday).
    """
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    if result.commits.empty:
        return pd.DataFrame({"day": days_order, "day_order": range(7), "commits": 0, "additions": 0, "deletions": 0})

    df = result.commits.copy()
    if "day_name" not in df.columns:
        df["day_name"] = pd.to_datetime(df["date"]).dt.day_name()
    
    agg = df.groupby("day_name", as_index=False).agg(
        commits=("commit", "count"),
        additions=("additions", "sum"),
        deletions=("deletions", "sum"),
    ).rename(columns={"day_name": "day"})

    full_days = pd.DataFrame({"day": days_order, "day_order": range(7)})
    merged = pd.merge(full_days, agg, on="day", how="left").fillna(0)
    merged["commits"] = merged["commits"].astype(int)
    merged["additions"] = merged["additions"].astype(int)
    merged["deletions"] = merged["deletions"].astype(int)
    return merged.sort_values("day_order")


def get_cumulative_growth(result: AnalysisResult) -> pd.DataFrame:
    """
    Computes cumulative commit count, cumulative insertions, deletions, and net lines over time.
    """
    if result.commits.empty:
        return pd.DataFrame(columns=["date", "cumulative_commits", "cumulative_net_lines", "cumulative_additions", "cumulative_deletions"])

    df = result.commits.sort_values("date").copy()
    daily = df.groupby("date", as_index=False).agg(
        commits=("commit", "count"),
        additions=("additions", "sum"),
        deletions=("deletions", "sum")
    ).sort_values("date")
    daily["cumulative_commits"] = daily["commits"].cumsum()
    daily["cumulative_additions"] = daily["additions"].cumsum()
    daily["cumulative_deletions"] = daily["deletions"].cumsum()
    daily["cumulative_net_lines"] = (daily["cumulative_additions"] - daily["cumulative_deletions"])
    return daily


def get_file_type_summary(repo_path: str, max_commits: int = 5000) -> pd.DataFrame:
    """
    Extracts distribution of modified file extensions (.py, .md, .json, etc.) and line counts.
    """
    if not repo_path or not str(repo_path).strip():
        return pd.DataFrame(columns=["extension", "files_count", "insertions", "deletions", "net_lines"])

    path = Path(repo_path).expanduser()
    if not path.exists() or not path.is_dir():
        return pd.DataFrame(columns=["extension", "files_count", "insertions", "deletions", "net_lines"])

    try:
        repo = Repo(path)
        if not repo.head.is_valid() or not repo.heads:
            return pd.DataFrame(columns=["extension", "files_count", "insertions", "deletions", "net_lines"])

        ext_stats = {}
        for commit in repo.iter_commits(max_count=max_commits):
            for file_path, stats in commit.stats.files.items():
                ext = Path(file_path).suffix.lower()
                if not ext:
                    ext = "other / no ext"
                if ext not in ext_stats:
                    ext_stats[ext] = {"files_count": 0, "insertions": 0, "deletions": 0}
                ext_stats[ext]["files_count"] += 1
                ext_stats[ext]["insertions"] += int(stats.get("insertions", 0))
                ext_stats[ext]["deletions"] += int(stats.get("deletions", 0))

        rows = [
            {
                "extension": k,
                "files_count": v["files_count"],
                "insertions": v["insertions"],
                "deletions": v["deletions"],
                "net_lines": v["insertions"] - v["deletions"],
            }
            for k, v in ext_stats.items()
        ]
        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values("files_count", ascending=False)
        return df
    except Exception:
        return pd.DataFrame(columns=["extension", "files_count", "insertions", "deletions", "net_lines"])


def get_commit_intent_breakdown(result: AnalysisResult) -> pd.DataFrame:
    """
    Classifies commits by intent tags (feat, fix, docs, refactor, test, style, chore, other).
    """
    if result.commits.empty:
        return pd.DataFrame(columns=["intent", "count", "percentage"])

    recognized = {"feat": "Features (feat)", "fix": "Bug Fixes (fix)", "docs": "Documentation (docs)",
                  "refactor": "Refactoring (refactor)", "test": "Testing (test)", "style": "Styling (style)",
                  "chore": "Maintenance (chore)", "perf": "Performance (perf)"}

    labels = []
    for msg in result.commits["message"]:
        prefix = msg.split(":")[0].strip().lower().split("(")[0]
        if prefix in recognized:
            labels.append(recognized[prefix])
        else:
            labels.append("General / Updates")

    df = pd.Series(labels).value_counts().reset_index()
    df.columns = ["intent", "count"]
    total = df["count"].sum()
    df["percentage"] = (df["count"] / total * 100).round(1)
    return df


def get_hourly_distribution(result: AnalysisResult) -> pd.DataFrame:
    """
    Extracts commit counts by hour of the day (0 to 23).
    """
    all_hours = pd.DataFrame({"hour": range(24)})
    if result.commits.empty or "hour" not in result.commits.columns:
        all_hours["commits"] = 0
        return all_hours

    hourly = result.commits.groupby("hour", as_index=False).agg(commits=("commit", "count"))
    merged = pd.merge(all_hours, hourly, on="hour", how="left").fillna(0)
    merged["commits"] = merged["commits"].astype(int)
    return merged


def get_time_of_day_distribution(result: AnalysisResult) -> pd.DataFrame:
    """
    Aggregates commits into Morning, Afternoon, Evening, and Night windows.
    """
    windows = [
        {"period": "🌅 Morning (6am–12pm)", "min": 6, "max": 12},
        {"period": "☀️ Afternoon (12pm–6pm)", "min": 12, "max": 18},
        {"period": "🌙 Evening (6pm–12am)", "min": 18, "max": 24},
        {"period": "🦉 Night Owl (12am–6am)", "min": 0, "max": 6},
    ]
    if result.commits.empty or "hour" not in result.commits.columns:
        return pd.DataFrame([{"period": w["period"], "commits": 0} for w in windows])

    counts = []
    for w in windows:
        if w["max"] == 24:
            c = ((result.commits["hour"] >= w["min"]) & (result.commits["hour"] < 24)).sum()
        else:
            c = ((result.commits["hour"] >= w["min"]) & (result.commits["hour"] < w["max"])).sum()
        counts.append({"period": w["period"], "commits": int(c)})

    return pd.DataFrame(counts)


def get_repository_health_metrics(result: AnalysisResult) -> dict:
    """
    Computes a Repository Health Index (0-100%) based on churn stability,
    commit velocity, and documentation ratio.
    """
    if result.commits.empty:
        return {"score": 0, "status": "No Commits", "churn_ratio": 0.0, "message_quality": "N/A"}

    total_commits = len(result.commits)
    total_adds = result.commits["additions"].sum()
    total_dels = result.commits["deletions"].sum()
    churn_ratio = float(total_dels / (total_adds + 1)) if total_adds > 0 else 0.0

    score = 75
    if total_commits >= 4:
        score += 10
    if total_commits >= 10:
        score += 5
    if churn_ratio <= 0.4:
        score += 10
    elif churn_ratio <= 0.7:
        score += 5

    # Check documentation presence
    has_docs = result.commits["message"].str.lower().str.contains("doc").any()
    if has_docs:
        score += 5

    score = min(100, max(20, score))

    if score >= 90:
        status = "🌟 Exceptional Health (Production Grade)"
    elif score >= 75:
        status = "🟢 Healthy & Actively Maintained"
    elif score >= 50:
        status = "🟡 Moderate Activity"
    else:
        status = "🔴 Needs Attention / Low Churn Stability"

    return {
        "score": score,
        "status": status,
        "churn_ratio": churn_ratio,
        "total_commits": total_commits,
    }


def get_contributor_awards(result: AnalysisResult) -> List[Dict[str, Any]]:
    """
    Generates superlative achievement badges for contributors based on commit analytics.
    """
    if result.developer_summary.empty:
        return []

    summary = result.developer_summary.copy()
    summary["net_lines"] = summary["additions"] - summary["deletions"]
    awards = []

    # MVP Committer
    mvp = summary.sort_values("commits", ascending=False).iloc[0]
    awards.append({
        "title": "🥇 Commit Leader (MVP)",
        "recipient": mvp["author"],
        "metric": f"{mvp['commits']} commits",
        "description": "Highest total commit count in repository history.",
        "icon": "🏆"
    })

    # Heavy Code Lifter
    lifter = summary.sort_values("additions", ascending=False).iloc[0]
    awards.append({
        "title": "🚀 Heavy Lifter",
        "recipient": lifter["author"],
        "metric": f"+{lifter['additions']:,} additions",
        "description": "Wrote the largest cumulative volume of new code lines.",
        "icon": "⚡"
    })

    # Code Cleaner / Refactorer
    cleaner = summary.sort_values("deletions", ascending=False).iloc[0]
    if cleaner["deletions"] > 0:
        awards.append({
            "title": "🧹 Refactor Champion",
            "recipient": cleaner["author"],
            "metric": f"-{cleaner['deletions']:,} deletions",
            "description": "Removed the most redundant/deprecated code lines.",
            "icon": "✨"
        })

    # Net Code Champion
    net_champ = summary.sort_values("net_lines", ascending=False).iloc[0]
    awards.append({
        "title": "🌟 Net Code Contributor",
        "recipient": net_champ["author"],
        "metric": f"+{net_champ['net_lines']:,} net LOC",
        "description": "Highest positive net codebase expansion impact.",
        "icon": "💎"
    })

    return awards


def create_demo_repository(target_path: Optional[str] = None) -> str:
    """
    Generates a realistic multi-author Git repository for instant demo and visual evaluation.
    Contains 16 commits from 4 developers across multiple modules with conventional commits.
    """
    if target_path:
        dest_dir = Path(target_path)
    else:
        dest_dir = Path(tempfile.gettempdir()) / "cbca321_demo_showcase_repo"

    dest_dir.mkdir(parents=True, exist_ok=True)
    repo = Repo.init(dest_dir)

    authors = [
        Actor("Arnav Rajput (Lead)", "arnavrajmd@gmail.com"),
        Actor("Sarah Chen (Backend)", "sarah.chen@dev.io"),
        Actor("Marcus Vance (Frontend)", "marcus.v@dev.io"),
        Actor("Elena Rostova (DevOps)", "elena.r@dev.io"),
    ]

    modules = [
        ("core/engine.py", "import time\n\ndef run():\n    return 'Engine v1'\n"),
        ("app/ui_components.py", "import streamlit as st\n\ndef render_card():\n    st.metric('Active', 100)\n"),
        ("tests/test_suite.py", "def test_engine():\n    assert True\n"),
        ("docs/architecture.md", "# System Architecture\n\n- UI Layer\n- Analytics Layer\n"),
        ("scripts/deploy.sh", "#!/bin/bash\necho 'Deploying microservices...'\n"),
        ("config/settings.json", "{\n  'environment': 'production',\n  'version': '2.0.0'\n}\n"),
    ]

    commit_messages = [
        "feat(core): initialize modular analytical data pipeline",
        "feat(ui): design high-contrast dashboard card containers",
        "test(core): implement regression tests for repository parsers",
        "docs: document data dictionary and module responsibilities",
        "feat(pipeline): add support for delta calculations",
        "refactor(ui): optimize interactive chart rendering",
        "fix(tests): resolve edge cases in author name resolution",
        "ci: configure automated pipeline validation",
        "perf(core): accelerate git commit log parsing",
        "style(ui): update color schemes to dark neon palette",
        "feat(export): add CSV and JSON data export handlers",
        "docs: finalize technical viva demonstration guide",
        "refactor(core): streamline author contribution aggregation",
        "feat(ui): add day-of-week velocity breakdown chart",
        "test(pipeline): verify multi-contributor isolation filters",
        "release: cut candidate build v2.0-showcase",
    ]

    for idx, msg in enumerate(commit_messages):
        author = authors[idx % len(authors)]
        mod_file, initial_content = modules[idx % len(modules)]
        fpath = dest_dir / mod_file
        fpath.parent.mkdir(parents=True, exist_ok=True)

        new_content = initial_content + f"\n# Commit {idx+1}: {msg}\ndef fn_{idx}():\n    return {idx * 10}\n"
        fpath.write_text(new_content, encoding="utf-8")
        repo.index.add([mod_file])
        repo.index.commit(msg, author=author, committer=author)

    return str(dest_dir)
