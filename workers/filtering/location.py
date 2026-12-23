import re

def matches_location(
    posting_location: str | None,
    requested_location: str
) -> bool:
    """ Checks if a location matches a requested location.

        Args:
            posting_location: The location listed in the job posting.
            requested_location: The location that the user desires.
        
        Returns:
            Whether or not the requested location matches the posting locations.
    """
    requested_location = requested_location.strip()

    if not requested_location:
        raise ValueError("Requested location cannot be empty.")

    if not posting_location or not posting_location.strip():
        return False

    pattern = rf"(?<!\w){re.escape(requested_location)}(?!\w)"

    return bool(re.search(pattern, posting_location, re.IGNORECASE))
    