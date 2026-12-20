import httpx
import re
from urllib.parse import urlparse
from models.job_posting import JobPosting
from collection.base import JobCollector
from uuid import UUID
from collection.utils import clean_description

VALID_HOSTNAMES = {
    "jobs.lever.co"
}

class LeverCollector(JobCollector):
    "Collector for Lever job postings"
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
    Extract job posting identifiers from a Lever URL.

    Args:
        url: The Lever job url.

    Returns:
        A tuple containing first the board token, and second the job ID

    Raises:
        ValueError: If the URL is invalid or unsupported.
    """
    parsed_url = urlparse(url)

    # validate host
    if parsed_url.hostname not in VALID_HOSTNAMES:
        raise ValueError("Unsupported Lever hostname.")
    
    # validate protocol
    if parsed_url.scheme != 'https':
        raise ValueError("Connection protocol must be https.")

    # validate path
    path_list = parsed_url.path.strip('/').split('/')
    if len(path_list) == 3 and path_list[2] != "apply":
        raise ValueError("Unsupported path suffix.")
    if len(path_list) not in {2, 3}:
        raise ValueError("Malformed path.")

    job_id = path_list[1]
    try:
        parsed_uuid = UUID(job_id)
    except ValueError:
        raise ValueError("Invalid job ID.") from None
    if str(parsed_uuid) != job_id.lower():
        raise ValueError("Invalid UUID format.")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", path_list[0]):
        raise ValueError("Invalid board token.")

    return (path_list[0], str(parsed_uuid))

def fetch_job_info(url: str) -> dict:
    """
    Gets the job page of a job posting as json based on the url.

    Args:
        url: The Lever job url.

    Returns:
        A dictionary containing the deserialized JSON response.

    Raises:
        ValueError: If the URL is invalid or unsupported.
        httpx.RequestError: When the a connection or network error occurs.
        httpx.HTTPStatusError: When the API returns an unsuccessful status.
    """
    site, job_id = extract_job_identifiers(url)
    response = httpx.get(f"https://api.lever.co/v0/postings/{site}/{job_id}", timeout=30)
    response.raise_for_status()
    return response.json()


def parse_job_data(data: dict) -> JobPosting:
    """
        Gets the job page of a job posting as json based on the url.

        Args:
            data: The Lever JSON thats been retrieved.

        Returns:
            A JobPosting object based on the provided dict.

        Raises:
            KeyError: If a required field is missing.
    """
    company, _ = extract_job_identifiers(data["hostedUrl"])
    return JobPosting(
        data["id"], 
        "lever", 
        data["text"], 
        company,
        (data.get("categories") or {}).get("location"), 
        extract_description(data), 
        data["hostedUrl"], 
        None, 
        None
    )


def extract_description(data: dict) -> str:
    """
        Given a Lever JSON object, extract description text.

        Args:
            data: JSON content.

        Returns:
            The description of the role extracted from the JSON.
    """
    sections = [data.get("descriptionPlain", "")]

    for section in data.get("lists", []):
        sections.append(section.get("text", ""))
        sections.append(clean_description(section.get("content", "")))

    sections.append(data.get("additionalPlain", ""))

    return "\n".join(section for section in sections if section)




