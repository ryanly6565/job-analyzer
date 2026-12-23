from models.job_posting import JobPosting

def deduplicate_postings(postings: list[JobPosting]) -> list[JobPosting]:
    """
        Method for removing duplicates from a list of job posting.

        Args:
            postings: The list of postings with some potential duplicates.;

        Returns:
            A list of postings with no duplicate postings from the same provider.
    """
    seen = set()
    return_list = []
    for posting in postings:
        source, external_id = posting.source, posting.external_id
        if (source, external_id) not in seen:
            return_list.append(posting)
            seen.add((source, external_id))

    return return_list