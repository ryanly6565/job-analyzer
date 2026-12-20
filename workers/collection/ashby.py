import httpx
import re
from urllib.parse import urlparse
from models.job_posting import JobPosting
from collection.base import JobCollector
from uuid import UUID
from collection.utils import clean_description

VALID_HOSTNAMES = {
    "jobs.ashbyhq.com"
}

class AshbyCollector(JobCollector):
    "Collector for Ashby job postings"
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
    Extract job posting identifiers from an Ashby URL.

    Args:
        url: The Ashby job url.

    Returns:
        A tuple containing first the board name, and second the job ID

    Raises:
        ValueError: If the URL is invalid or unsupported or if the job is unlisted.
    """
    parsed_url = urlparse(url)

    # validate host
    if parsed_url.hostname not in VALID_HOSTNAMES:
        raise ValueError("Unsupported Ashby hostname.")
    
    # validate protocol
    if parsed_url.scheme != 'https':
        raise ValueError("Connection protocol must be https.")

    # validate path
    path_list = parsed_url.path.strip('/').split('/')
    if len(path_list) == 3 and path_list[2] != "application":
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
        raise ValueError("Invalid board name.")

    return (path_list[0], str(parsed_uuid))

def fetch_job_info(url: str) -> dict:
    """
    Gets the job page of a job posting as json based on the url.

    Args:
        url: The Ashby job url.

    Returns:
        A dictionary containing the deserialized JSON response.

    Raises:
        ValueError: If the URL is invalid or unsupported.
        httpx.RequestError: When the a connection or network error occurs.
        httpx.HTTPStatusError: When the API returns an unsuccessful status.
    """
    board_name, job_id = extract_job_identifiers(url)
    response = httpx.get(f"https://api.ashbyhq.com/posting-api/job-board/{board_name}", timeout=30)
    response.raise_for_status()

    # ashby can return multiple jobs, iterate over them to find the desired url
    for job in response.json()["jobs"]:
        _, curr_job_id = extract_job_identifiers(job["jobUrl"])
        if job.get("isListed") is False:
            continue
        if curr_job_id == job_id:
            return job

    raise ValueError("Job is missing from list of jobs.")


def parse_job_data(data: dict) -> JobPosting:
    """
        Gets the job page of a job posting as json based on the url as standardized data.

        Args:
            data: The Ashby JSON thats been retrieved.

        Returns:
            A JobPosting object based on the provided dict.

        Raises:
            KeyError: If a required field is missing.
    """
    company, job_id = extract_job_identifiers(data["jobUrl"])
    return JobPosting(
        job_id, 
        "ashby", 
        data["title"], 
        company,
        data.get("location"),
        data["descriptionPlain"], 
        data["jobUrl"], 
        data.get("publishedAt"), 
        None
    )

