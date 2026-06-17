from firecrawl import FirecrawlApp

from config.settings import (
    FIRECRAWL_API_KEY,
    MAX_FIRECRAWL_QUERIES
)

from config.sources import (
    FIRECRAWL_QUERIES
)


def get_firecrawl_news():

    if not FIRECRAWL_API_KEY:
        print(
            "[Firecrawl] No API key."
        )
        return []

    app = FirecrawlApp(
        api_key=FIRECRAWL_API_KEY
    )

    results = []

    for query in FIRECRAWL_QUERIES[
        :MAX_FIRECRAWL_QUERIES
    ]:

        try:

            response = app.search(
                query=query,
                limit=5
            )

            items = getattr(
                response,
                "data",
                []
            )

            for item in items:

                results.append(
                    {
                        "title":
                        getattr(
                            item,
                            "title",
                            ""
                        ),

                        "url":
                        getattr(
                            item,
                            "url",
                            ""
                        ),

                        "snippet":
                        str(
                            getattr(
                                item,
                                "description",
                                ""
                            )
                        )[:300],

                        "source":
                        "Firecrawl",

                        "query":
                        query
                    }
                )

        except Exception as e:

            print(
                f"[Firecrawl] Query '{query}' error: {e}"
            )

    return results
