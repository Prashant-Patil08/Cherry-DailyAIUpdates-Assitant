import requests

from config.settings import (
    MAX_MODELS
)


HF_MODELS_URL = (
    "https://huggingface.co/api/models"
)

HF_SPACES_URL = (
    "https://huggingface.co/api/spaces"
)

HF_DATASETS_URL = (
    "https://huggingface.co/api/datasets"
)


def get_trending_models():

    try:

        response = requests.get(
            HF_MODELS_URL,
            params={
                "limit": MAX_MODELS,
                "sort": "downloads",
                "direction": -1
            },
            timeout=20
        )

        response.raise_for_status()

        models = response.json()

        results = []

        for model in models:

            results.append(
                {
                    "id":
                    model.get(
                        "id",
                        ""
                    ),

                    "downloads":
                    model.get(
                        "downloads",
                        0
                    ),

                    "likes":
                    model.get(
                        "likes",
                        0
                    ),

                    "pipeline_tag":
                    model.get(
                        "pipeline_tag",
                        ""
                    ),

                    "url":
                    f"https://huggingface.co/{model.get('id','')}",

                    "source":
                    "HuggingFace"
                }
            )

        return results

    except Exception as e:

        print(
            f"[HF Models] Error: {e}"
        )

        return []


def get_trending_spaces():

    try:

        response = requests.get(
            HF_SPACES_URL,
            params={
                "limit": 10
            },
            timeout=20
        )

        response.raise_for_status()

        spaces = response.json()

        return [
            {
                "id":
                s.get(
                    "id",
                    ""
                ),

                "likes":
                s.get(
                    "likes",
                    0
                ),

                "sdk":
                s.get(
                    "sdk",
                    ""
                ),

                "url":
                f"https://huggingface.co/spaces/{s.get('id','')}"
            }
            for s in spaces[:10]
        ]

    except Exception as e:

        print(
            f"[HF Spaces] Error: {e}"
        )

        return []


def get_trending_datasets():

    try:

        response = requests.get(
            HF_DATASETS_URL,
            params={
                "limit": 10
            },
            timeout=20
        )

        response.raise_for_status()

        datasets = response.json()

        return [
            {
                "id":
                d.get(
                    "id",
                    ""
                ),

                "downloads":
                d.get(
                    "downloads",
                    0
                ),

                "likes":
                d.get(
                    "likes",
                    0
                ),

                "url":
                f"https://huggingface.co/datasets/{d.get('id','')}"
            }
            for d in datasets[:10]
        ]

    except Exception as e:

        print(
            f"[HF Datasets] Error: {e}"
        )

        return []
