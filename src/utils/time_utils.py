import datetime
import pytz

def get_initial_balance_period(date_to_check):
    """
    Calculates the start and end of the Initial Balance period for a given date in ET.

    For US markets, this is the first hour of the regular trading session (9:30-10:30 AM ET).
    This function correctly handles daylight saving changes.

    Args:
        date_to_check (datetime.date): The date for which to calculate the period.

    Returns:
        tuple: A tuple containing two timezone-aware datetime objects:
               (initial_balance_start, initial_balance_end)
    """
    eastern = pytz.timezone('America/New_York')
    
    # Define the start and end times for the Initial Balance period
    ib_start_time = datetime.time(9, 30)
    ib_end_time = datetime.time(10, 30)

    # Combine the date with the start and end times
    start_datetime_naive = datetime.datetime.combine(date_to_check, ib_start_time)
    end_datetime_naive = datetime.datetime.combine(date_to_check, ib_end_time)

    # Localize the naive datetime objects to the Eastern timezone
    # This correctly handles whether the date is in EST or EDT
    initial_balance_start = eastern.localize(start_datetime_naive)
    initial_balance_end = eastern.localize(end_datetime_naive)
    
    return initial_balance_start, initial_balance_end