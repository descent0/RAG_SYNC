
import requests
import trafilatura


def open_url(url: str):
    """
    Fetch a webpage and extract its main readable content.
    """

    try:
        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        html = response.text

        content = trafilatura.extract(
            html,
            include_links=True,
            include_tables=True
        )

        if not content:
            return {
                "error": "Could not extract readable content from this webpage.",
                "url": url
            }

        return {
            "url": url,
            "content": content
        }

    except requests.RequestException as error:
        return {
            "error": str(error),
            "url": url
        }
