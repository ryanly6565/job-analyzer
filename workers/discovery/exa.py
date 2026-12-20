import os
import httpx
from dotenv import load_dotenv
from models.search_result import SearchResult
from discovery.base import SearchProvider
load_dotenv()

exa_api_key = os.environ["EXA_API_KEY"]

class ExaSearchProvider(SearchProvider):
    """ Search provider for Eva search provider. """
    def __init__(self, api_key: str):
        self._api_key = api_key

    def search(self, keywords: str, location: str, seniority: str = "", limit: int = 10) -> list[SearchResult]:
        """ 
        Discover job postings using the Exa search API.

        Raises:
            ValueError: If the parameters are invalid.
            httpx.RequestError: When the a connection or network error occurs.
            httpx.HTTPStatusError: When the API returns an unsuccessful status.
        """
        # input validation
        if not keywords.strip():
            raise ValueError("Search keywords cannot be empty")
        if not location.strip():
            raise ValueError("Location cannot be empty")
        if limit < 1 or limit > 10:
            raise ValueError("Limit must be between 1 and 10.")
        if type(limit) is not int:
            raise ValueError("Limit must be an int")

        # retrieve search results
        response = httpx.post(
            "https://api.exa.ai/search",
            headers={ 'x-api-key' : exa_api_key },
            json= {
                'query' : f'{seniority} {keywords} openings in {location} with job descriptions',
                'numResults' : limit,
                'type' : 'lite',
                'includeDomains' : [
                    "jobs.lever.co",
                    "job-boards.greenhouse.io",
                    "boards.greenhouse.io",
                    "jobs.ashbyhq.com"
                ]
            },
            timeout=30
        )
    
        response.raise_for_status()

        # create list of search result objects
        json_result = response.json()
        search_results = []
        for job in json_result['results']:
            search_results.append(SearchResult(job['title'], job['url'], 'exa', job.get("publishedDate")))

        return search_results
