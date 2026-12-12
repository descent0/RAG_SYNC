
from ddgs import DDGS


def search_web(query: str, max_results: int = 5):
    """
    Search the web for information about a given query.
    """
    print("CALLED SEARCH")
    try:
        with DDGS(timeout=20) as ddgs:
            results = ddgs.text(
                query,
                max_results=max_results,
                backend="auto"
            )

        return [
            {
                "title": result.get("title"),
                "url": result.get("href"),
                "snippet": result.get("body")
            }
            for result in results
        ]

    except Exception as error:
        return {
            "error": str(error)
        }
