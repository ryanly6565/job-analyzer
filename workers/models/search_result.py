from dataclasses import dataclass

@dataclass
class SearchResult:
    """ A potential job posting discovered by a search provider.

    Attributes:
        title: Title of the search result returned by the search provider.
        url: The URL of the discovered posting.
        provider: Search provider that discovered the posting.
        publish_date: Publication date of the posting as reported by the provider, if provided.
    """
    title: str
    url: str
    provider: str
    publish_date: str | None