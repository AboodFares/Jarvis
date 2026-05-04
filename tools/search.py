import webbrowser
from urllib.parse import quote_plus


def web_search(query: str) -> str:
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    return f"Opened a Google search for: {query}"
