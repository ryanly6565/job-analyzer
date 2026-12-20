from dataclasses import dataclass

@dataclass
class JobPosting:
    """ A job posting whose information has been collected.

    Attributes:
        external_id: ID of the posting that the site uses.
        source: The host of this posting.
        title: Title of the job.
        company: Company the job is employed by.
        location: Where the job is.
        description: Job description.
        url: The URL of the discovered posting.
        published_date: Publication date of the posting if given.
        updated_date: Date the posting was last updated if given.
    """
    external_id: str
    source: str
    title: str
    company: str
    location: str | None
    description: str
    url: str
    published_date: str | None
    updated_date: str | None
