from models.job_posting import JobPosting
from filtering.location import matches_location
from filtering.seniority import matches_seniority

def filter_postings(
    postings: list[JobPosting],
    location: str,
    seniority: str = ""
) -> list[JobPosting]:
    """ Check if job matches user requirements.
    
    Args:
        postings: A list of Job Postings to look at.
        location: The requested job location.
        seniority: The requested job seniority level.
        
    Returns:
        A filtered list of job postings.
    """
    filtered_postings = []
    for posting in postings:
        if matches_location(posting.location, location) and matches_seniority(posting.title, seniority):
            filtered_postings.append(posting)

    return filtered_postings