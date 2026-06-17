
from agent.memory import (
    get_yesterday_repos,
    get_yesterday_models
)


def detect_repo_changes(today_repos: list) -> dict:

    yesterday_data = get_yesterday_repos()

    yesterday = {
        r["name"]: r["stars"]
        for r in yesterday_data
    }

    today = {
        r["name"]: r["stars"]
        for r in today_repos
    }

    new_repos = [
        repo
        for repo in today_repos
        if repo["name"] not in yesterday
    ]

    dropped_repos = [
        repo_name
        for repo_name in yesterday
        if repo_name not in today
    ]

    star_growth = []

    for repo_name, stars in today.items():

        if repo_name not in yesterday:
            continue

        delta = stars - yesterday[repo_name]

        if delta > 0:

            star_growth.append(
                {
                    "name": repo_name,
                    "yesterday": yesterday[repo_name],
                    "today": stars,
                    "delta": delta
                }
            )

    star_growth.sort(
        key=lambda x: x["delta"],
        reverse=True
    )

    return {
        "new_repos": new_repos,
        "dropped_repos": dropped_repos,
        "star_growth": star_growth[:10],
        "total_tracked_yesterday": len(yesterday),
        "total_tracked_today": len(today)
    }


def detect_model_changes(today_models: list) -> dict:

    yesterday_models = get_yesterday_models()

    yesterday = {
        m["model_id"]: m.get(
            "downloads",
            0
        )
        for m in yesterday_models
    }

    today = {
        m.get("id", ""): m.get(
            "downloads",
            0
        )
        for m in today_models
        if m.get("id")
    }

    new_models = [
        model
        for model in today_models
        if model.get("id")
        and model["id"] not in yesterday
    ]

    dropped_models = [
        model_id
        for model_id in yesterday
        if model_id not in today
    ]

    download_growth = []

    for model_id, downloads in today.items():

        if model_id not in yesterday:
            continue

        delta = (
            downloads
            - yesterday[model_id]
        )

        if delta > 0:

            download_growth.append(
                {
                    "model_id": model_id,
                    "yesterday": yesterday[model_id],
                    "today": downloads,
                    "delta": delta
                }
            )

    download_growth.sort(
        key=lambda x: x["delta"],
        reverse=True
    )

    return {
        "new_models": new_models,
        "dropped_models": dropped_models,
        "download_growth": download_growth[:10],
        "total_models_yesterday": len(yesterday),
        "total_models_today": len(today)
    }


def format_changes_for_prompt(
    repo_changes: dict,
    model_changes: dict
) -> str:

    lines = []

    lines.append(
        "=== CHANGE DETECTION ==="
    )

    # Repositories

    if repo_changes["new_repos"]:

        lines.append(
            "\nNEW GITHUB REPOSITORIES:"
        )

        for repo in repo_changes[
            "new_repos"
        ][:5]:

            lines.append(
                f"- {repo['name']} "
                f"({repo['stars']:,} stars)"
            )

    if repo_changes["star_growth"]:

        lines.append(
            "\nFASTEST GROWING REPOSITORIES:"
        )

        for repo in repo_changes[
            "star_growth"
        ][:5]:

            lines.append(
                f"- {repo['name']} "
                f"+{repo['delta']:,} stars "
                f"({repo['yesterday']:,}"
                f" → {repo['today']:,})"
            )

    if repo_changes["dropped_repos"]:

        lines.append(
            "\nREPOSITORIES NO LONGER TRENDING:"
        )

        for repo in repo_changes[
            "dropped_repos"
        ][:5]:

            lines.append(
                f"- {repo}"
            )

    # Models

    if model_changes["new_models"]:

        lines.append(
            "\nNEW HUGGING FACE MODELS:"
        )

        for model in model_changes[
            "new_models"
        ][:5]:

            lines.append(
                f"- {model.get('id', 'unknown')}"
            )

    if model_changes["download_growth"]:

        lines.append(
            "\nFASTEST GROWING MODELS:"
        )

        for model in model_changes[
            "download_growth"
        ][:5]:

            lines.append(
                f"- {model['model_id']} "
                f"+{model['delta']:,} downloads "
                f"({model['yesterday']:,}"
                f" → {model['today']:,})"
            )

    if model_changes["dropped_models"]:

        lines.append(
            "\nMODELS NO LONGER TRENDING:"
        )

        for model in model_changes[
            "dropped_models"
        ][:5]:

            lines.append(
                f"- {model}"
            )

    return "\n".join(lines)

