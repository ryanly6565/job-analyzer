import httpx
import re
from urllib.parse import urlparse
from models.job_posting import JobPosting
from collection.base import JobCollector
from collection.utils import clean_description

VALID_HOSTNAMES = {
    "job-boards.greenhouse.io",
    "boards.greenhouse.io"
}

class GreenhouseCollector(JobCollector):
    "Collector for Greenhouse job postings"
    def supports(self, url: str) -> bool:
        try:
            extract_job_identifiers(url)
            return True
        except ValueError:
            return False

    def collect(self, url: str) -> JobPosting:
        return parse_job_data(fetch_job_info(url))

def extract_job_identifiers(url: str) -> tuple[str, str]:
    """
    Extract job posting identifiers from a Greenhouse URL.

    Args:
        url: The Greenhouse job url.

    Returns:
        A tuple containing first the board token, and second the job ID

    Raises:
        ValueError: If the URL is invalid or unsupported.
    """
    parsed_url = urlparse(url)

    # validate host
    if parsed_url.hostname not in VALID_HOSTNAMES:
        raise ValueError("Unsupported Greenhouse hostname.")
    
    # validate protocol
    if parsed_url.scheme != 'https':
        raise ValueError("Connection protocol must be https.")

    # validate path
    path_list = parsed_url.path.strip('/').split('/')

    if len(path_list) != 3 or path_list[1] != "jobs":
        raise ValueError("Malformed path.")
    if not path_list[-1].isdigit():
        raise ValueError("Non-numeric ID.")
    if not path_list[-1].isascii():
        raise ValueError("Non-ASCII ID.")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", path_list[0]):
        raise ValueError("Invalid board token.")

    return (path_list[0], path_list[-1])

def fetch_job_info(url: str) -> dict:
    """
    Gets the job page of a job posting as json based on the url.

    Args:
        url: The Greenhouse job url.

    Returns:
        A dictionary containing the deserialized JSON response.

    Raises:
        ValueError: If the URL is invalid or unsupported.
        httpx.RequestError: When the a connection or network error occurs.
        httpx.HTTPStatusError: When the API returns an unsuccessful status.
    """
    board_token, job_id = extract_job_identifiers(url)
    response = httpx.get(f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs/{job_id}", timeout=30)
    response.raise_for_status()
    return response.json()


def parse_job_data(data: dict) -> JobPosting:
    """
        Gets the job page of a job posting as json based on the url.

        Args:
            data: The Greenhouse JSON thats been retrieved.

        Returns:
            A JobPosting object based on the provided dict.

        Raises:
            KeyError: If a required field is missing.
    """
    return JobPosting(
        str(data["id"]), 
        "greenhouse", 
        data["title"], 
        data["company_name"], 
        (data.get("location") or {}).get("name"), 
        clean_description(data["content"]), 
        data["absolute_url"], 
        data.get("first_published"), 
        data.get("updated_at")
    )


