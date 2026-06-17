from github import Github, GithubException
from config.settings import GITHUB_TOKEN
from config.sources import WATCHED_REPOS
from datetime import datetime, timedelta
import time


def get_recent_releases(days: int = 3) -> list:
    """
    Check watched repos for releases in the last N days.
    """
    gh = Github(GITHUB_TOKEN)
    cutoff = datetime.utcnow() - timedelta(days=days)
    releases = []

    for repo_name in WATCHED_REPOS:
        try:
            repo = gh.get_repo(repo_name)
            for release in repo.get_releases()[:3]:
                if release.published_at and release.published_at.replace(tzinfo=None) > cutoff:
                    releases.append({
                        "repo": repo_name,
                        "tag": release.tag_name,
                        "name": release.title or release.tag_name,
                        "url": release.html_url,
                        "published": str(release.published_at)[:10],
                        "body": (release.body or "")[:300],
                    })
            time.sleep(0.5)
        except GithubException:
            pass
        except Exception as e:
            print(f"[GitHub Releases] {repo_name}: {e}")

    return releases