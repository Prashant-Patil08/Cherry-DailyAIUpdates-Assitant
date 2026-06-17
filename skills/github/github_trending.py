from github import Github, GithubException
from config.settings import GITHUB_TOKEN, MAX_REPOS
from config.sources import GITHUB_QUERIES
import time


def get_trending_repos() -> list:
    """
    Search GitHub across multiple AI-focused queries.
    Returns deduplicated, sorted list of repos.
    """
    gh = Github(GITHUB_TOKEN)
    seen = set()
    results = []

    for query in GITHUB_QUERIES:
        try:
            repos = gh.search_repositories(
                query=query,
                sort="stars",
                order="desc"
            )
            for repo in repos[:8]:
                if repo.full_name in seen:
                    continue
                seen.add(repo.full_name)
                results.append({
                    "name": repo.full_name,
                    "stars": repo.stargazers_count,
                    "forks": repo.forks_count,
                    "description": repo.description or "",
                    "url": repo.html_url,
                    "language": repo.language or "",
                    "topics": repo.get_topics()[:5],
                    "updated": str(repo.updated_at)[:10],
                    "source": "GitHub",
                })
            time.sleep(1)  # Respect rate limits
        except GithubException as e:
            print(f"[GitHub] Query error: {e}")
        except Exception as e:
            print(f"[GitHub] Error: {e}")

    # Sort by stars and limit
    results.sort(key=lambda x: x["stars"], reverse=True)
    return results[:MAX_REPOS]