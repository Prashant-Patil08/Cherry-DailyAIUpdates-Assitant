import arxiv

from config.settings import (
    MAX_PAPERS
)

from config.sources import (
    ARXIV_QUERIES
)


def get_latest_papers():

    client = arxiv.Client()

    seen = set()

    results = []

    for query in ARXIV_QUERIES:

        try:

            search = arxiv.Search(
                query=query,
                max_results=6,
                sort_by=arxiv.SortCriterion.SubmittedDate
            )

            for paper in client.results(
                search
            ):

                paper_id = (
                    paper.entry_id
                    .split("/")[-1]
                )

                if paper_id in seen:
                    continue

                seen.add(
                    paper_id
                )

                results.append(
                    {
                        "arxiv_id":
                        paper_id,

                        "title":
                        paper.title,

                        "authors":
                        [
                            a.name
                            for a in paper.authors[:4]
                        ],

                        "summary":
                        paper.summary[:500],

                        "url":
                        paper.entry_id,

                        "published":
                        str(
                            paper.published
                        )[:10],

                        "categories":
                        paper.categories[:3],

                        "source":
                        "ArXiv"
                    }
                )

        except Exception as e:

            print(
                f"[ArXiv] Query error: {e}"
            )

    return results[
        :MAX_PAPERS
    ]
