import re

SENIOR_LEVEL_TITLES = [
    "senior",
    "sr",
    "principal",
    "distinguished",
    "staff engineer",
    "staff software engineer",
    "staff software developer",
    "staff backend engineer",
    "staff frontend engineer",
    "staff full stack engineer",
    "technical lead",
    "tech lead",
    "team lead",
    "lead developer",
    "lead engineer",
    "lead software developer",
    "lead software engineer",
    "lead backend engineer",
    "lead frontend engineer",
    "engineering manager",
    "software development manager",
    "software engineering manager",
    "director of engineering",
    "engineering director",
    "head of engineering",
    "vp of engineering",
    "vice president of engineering",
    "chief technology officer",
    "cto"
]

ENTRY_LEVEL_TITLES = [
    "junior",
    "jr",
    "entry level",
    "entry-level",
    "new grad",
    "new graduate",
    "recent graduate",
    "early career",
    "intern",
    "internship",
    "co-op",
    "coop",
    "trainee",
    "apprentice"
]

MID_LEVEL_TITLES = [
    "mid level",
    "mid-level",
    "intermediate"
]

SENIORITY_EXCLUSIONS = {
    "junior": SENIOR_LEVEL_TITLES + MID_LEVEL_TITLES,
    "mid": ENTRY_LEVEL_TITLES + SENIOR_LEVEL_TITLES,
    "senior": ENTRY_LEVEL_TITLES + MID_LEVEL_TITLES
}

def matches_seniority(
    posting_title: str,
    requested_seniority: str = ""
) -> bool:
    """ Function for determining if job should be rejected based on seniority. 
    
    Args:
        posting_title: The location listed in the job posting.
        requested_seniority: The location that the user desires.
        
    Returns:
        Boolean describing if job should be accepted based on seniority.
    """
    requested_seniority = requested_seniority.strip().lower()

    if requested_seniority == "":
        return True

    if requested_seniority not in SENIORITY_EXCLUSIONS:
        raise ValueError("Unsupported seniority level.")

    requested_seniority = requested_seniority.lower()
    for exclusion in SENIORITY_EXCLUSIONS[requested_seniority]:
        pattern = rf"(?<!\w){re.escape(exclusion)}(?!\w)"

        if re.search(pattern, posting_title, re.IGNORECASE):
            return False

    return True