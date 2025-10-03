import datetime
import pytz
from src.utils.time_utils import get_initial_balance_period

def convert_to_eastern(timestamp):
    """
    Converts a timestamp to the 'America/New_York' timezone.

    Args:
        timestamp (datetime.datetime): The timestamp to convert. 
                                       It can be timezone-aware or naive.

    Returns:
        datetime.datetime: A new timezone-aware datetime object in ET.
    """
    eastern = pytz.timezone('America/New_York')
    if timestamp.tzinfo is None:
        # If the timestamp is naive, localize it to UTC first, then convert
        timestamp = pytz.utc.localize(timestamp)
    return timestamp.astimezone(eastern)

def is_in_initial_balance(timestamp):
    """
    Checks if a given timestamp is within the Initial Balance period.

    Args:
        timestamp (datetime.datetime): The timestamp to check.

    Returns:
        bool: True if the timestamp is within the Initial Balance period, False otherwise.
    """
    # Ensure the timestamp is in the same timezone as the IB period for comparison
    eastern_timestamp = convert_to_eastern(timestamp)
    
    # Get the Initial Balance period for the date of the timestamp
    ib_start, ib_end = get_initial_balance_period(eastern_timestamp.date())
    
    # Check if the timestamp is within the half-open interval [start, end)
    return ib_start <= eastern_timestamp < ib_end