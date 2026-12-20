from html import unescape
from bs4 import BeautifulSoup

def clean_description(content: str) -> str:
    """
        Cleans up the HTML string.

        Args:
            content: HTML content.

        Returns:
            A clean version of the text
    """
    unescaped_html = unescape(content)
    soup = BeautifulSoup(unescaped_html, "html.parser")
    return soup.get_text(separator=" ", strip=True)
