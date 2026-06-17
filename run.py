"""
Cherry AI Research Intelligence System
Main orchestrator — runs the full daily digest pipeline.

Usage:
    python run.py              # Daily digest
    python run.py --weekly     # Weekly digest
    python run.py --monthly    # Monthly digest
    python run.py --no-email   # Skip email (test mode)
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

# ── Local imports ──────────────────────────────────────────
from agent.memory import init_db, save_report, save_repos, save_models, save_papers, get_stats
from agent.hermes_agent import run_agent
from agent.change_detector import detect_repo_changes, detect_model_changes, format_changes_for_prompt
from agent.scoring import rank_items, deduplicate

from skills.github.github_trending import get_trending_repos
from skills.github.github_releases import get_recent_releases
from skills.huggingface.hf_trending import get_trending_models, get_trending_spaces, get_trending_datasets
from skills.arxiv.arxiv_papers import get_latest_papers
from skills.news.ai_news import get_rss_news
from skills.search.firecrawl_search import get_firecrawl_news
from skills.search.tavily_search import get_tavily_news
from skills.email.email_sender import send_email

from reports.html_report import build_html, save_report_file

console = Console()


def parse_args():
    parser = argparse.ArgumentParser(description="Cherry AI Research Assistant")
    parser.add_argument("--weekly", action="store_true", help="Run weekly digest")
    parser.add_argument("--monthly", action="store_true", help="Run monthly digest")
    parser.add_argument("--no-email", action="store_true", help="Skip email delivery")
    return parser.parse_args()


def collect_all_data() -> dict:
    """
    Run all data collection skills in sequence.
    Returns structured payload for Gemini.
    """
    console.print("\n[bold cyan]── Cherry AI Research System ──[/bold cyan]")
    console.print(f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:

        task = progress.add_task("Fetching RSS news (15 feeds)...", total=None)
        rss_news = get_rss_news()
        progress.update(task, description=f"✅ RSS news: {len(rss_news)} items")

        task2 = progress.add_task("Searching with Firecrawl...", total=None)
        firecrawl_news = get_firecrawl_news()
        progress.update(task2, description=f"✅ Firecrawl: {len(firecrawl_news)} items")

        task3 = progress.add_task("Searching with Tavily...", total=None)
        tavily_news = get_tavily_news()
        progress.update(task3, description=f"✅ Tavily: {len(tavily_news)} items")

        task4 = progress.add_task("Fetching GitHub trending repos...", total=None)
        github_repos = get_trending_repos()
        progress.update(task4, description=f"✅ GitHub repos: {len(github_repos)}")

        task5 = progress.add_task("Checking watched repo releases...", total=None)
        github_releases = get_recent_releases(days=3)
        progress.update(task5, description=f"✅ GitHub releases: {len(github_releases)}")

        task6 = progress.add_task("Fetching HuggingFace trending models...", total=None)
        hf_models = get_trending_models()
        hf_spaces = get_trending_spaces()
        hf_datasets = get_trending_datasets()
        progress.update(task6, description=f"✅ HF models: {len(hf_models)}, spaces: {len(hf_spaces)}")

        task7 = progress.add_task("Fetching arXiv papers...", total=None)
        papers = get_latest_papers()
        progress.update(task7, description=f"✅ Papers: {len(papers)}")

    # Combine and rank news
    all_news = rss_news + firecrawl_news + tavily_news
    all_news = deduplicate(all_news, key="title")
    all_news = rank_items(all_news)

    console.print(f"\n[green]Total items collected:[/green]")
    console.print(f"  News: {len(all_news)} | Repos: {len(github_repos)} | Models: {len(hf_models)} | Papers: {len(papers)}")

    return {
        "news": all_news[:30],           # Top 30 ranked news items
        "github_repos": github_repos,
        "github_releases": github_releases,
        "huggingface": {
            "models": hf_models,
            "spaces": hf_spaces,
            "datasets": hf_datasets,
        },
        "papers": papers,
    }


def main():
    args = parse_args()

    # ── Init DB ───────────────────────────────────────────
    init_db()

    # ── Determine report type ─────────────────────────────
    if args.weekly:
        report_type = "weekly"
        prompt_path = Path("prompts/weekly_digest.md")
        email_subject = "🍒 Cherry AI Weekly Brief"
    elif args.monthly:
        report_type = "monthly"
        prompt_path = Path("prompts/monthly_digest.md")
        email_subject = "🍒 Cherry AI Monthly Report"
    else:
        report_type = "daily"
        prompt_path = Path("prompts/daily_digest.md")
        email_subject = f"🍒 Cherry AI Daily Digest — {datetime.now().strftime('%b %d')}"

    prompt_template = prompt_path.read_text(encoding="utf-8")

    # ── Collect data ──────────────────────────────────────
    data = collect_all_data()

    # ── Change detection ──────────────────────────────────
    console.print("\n[cyan]Running change detection...[/cyan]")
    repo_changes = detect_repo_changes(data["github_repos"])
    model_changes = detect_model_changes(data["huggingface"]["models"])
    change_summary = format_changes_for_prompt(repo_changes, model_changes)
    console.print(f"  New repos: {len(repo_changes['new_repos'])} | Star growth tracked: {len(repo_changes['star_growth'])}")

    # ── Run Gemini agent ──────────────────────────────────
    console.print("\n[cyan]Running Gemini analysis...[/cyan]")
    digest = run_agent(
        prompt_template=prompt_template,
        data_payload=data,
        change_summary=change_summary,
    )

    console.print("[green]✅ Digest generated.[/green]")

    # ── Save to database ──────────────────────────────────
    save_repos(data["github_repos"])
    save_models(data["huggingface"]["models"])
    save_papers(data["papers"])

    stats = {
        "news_count": len(data["news"]),
        "repo_count": len(data["github_repos"]),
        "model_count": len(data["huggingface"]["models"]),
        "paper_count": len(data["papers"]),
    }

    html = build_html(digest, report_type=report_type.capitalize(), stats=stats)
    report_id = save_report(digest, html=html, report_type=report_type)
    file_path = save_report_file(digest, report_type=report_type)

    console.print(f"[green]✅ Report saved.[/green] ID: {report_id} | File: {file_path}")

    # ── Print digest to console ───────────────────────────
    console.print("\n" + "─" * 60)
    console.print(digest)
    console.print("─" * 60 + "\n")

    # ── Send email ────────────────────────────────────────
    if not args.no_email:
        console.print("[cyan]Sending email...[/cyan]")
        send_email(html, subject=email_subject)
    else:
        console.print("[yellow]Email skipped (--no-email)[/yellow]")

    console.print("\n[bold green]🍒 Cherry complete.[/bold green]")


if __name__ == "__main__":
    main()