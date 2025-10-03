import unittest
import datetime
import pytz
from src.utils.time_utils import get_initial_balance_period

class TestTimeUtils(unittest.TestCase):

    def test_get_initial_balance_period_dst(self):
        """Test Initial Balance period during Daylight Saving Time (e.g., in summer)."""
        # A date in summer when EDT is active
        summer_date = datetime.date(2024, 7, 15)
        ib_start, ib_end = get_initial_balance_period(summer_date)

        # In summer, New York is UTC-4
        eastern = pytz.timezone('America/New_York')
        expected_start = eastern.localize(datetime.datetime(2024, 7, 15, 9, 30))
        expected_end = eastern.localize(datetime.datetime(2024, 7, 15, 10, 30))

        self.assertEqual(ib_start, expected_start)
        self.assertEqual(ib_end, expected_end)
        self.assertEqual(ib_start.tzinfo.utcoffset(ib_start), datetime.timedelta(hours=-4))

    def test_get_initial_balance_period_std(self):
        """Test Initial Balance period during Standard Time (e.g., in winter)."""
        # A date in winter when EST is active
        winter_date = datetime.date(2024, 1, 15)
        ib_start, ib_end = get_initial_balance_period(winter_date)

        # In winter, New York is UTC-5
        eastern = pytz.timezone('America/New_York')
        expected_start = eastern.localize(datetime.datetime(2024, 1, 15, 9, 30))
        expected_end = eastern.localize(datetime.datetime(2024, 1, 15, 10, 30))

        self.assertEqual(ib_start, expected_start)
        self.assertEqual(ib_end, expected_end)
        self.assertEqual(ib_start.tzinfo.utcoffset(ib_start), datetime.timedelta(hours=-5))

if __name__ == '__main__':
    unittest.main()