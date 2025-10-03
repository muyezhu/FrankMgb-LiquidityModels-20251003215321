import unittest
import datetime
import pytz
from src.data_handler.data_handler import convert_to_eastern, is_in_initial_balance

class TestDataHandler(unittest.TestCase):

    def test_convert_to_eastern_naive(self):
        """Test converting a naive timestamp to Eastern Time."""
        # Naive timestamp, assuming UTC
        naive_time = datetime.datetime(2024, 7, 15, 13, 30) # 1:30 PM UTC is 9:30 AM EDT
        eastern_time = convert_to_eastern(naive_time)
        
        eastern = pytz.timezone('America/New_York')
        expected_time = eastern.localize(datetime.datetime(2024, 7, 15, 9, 30))
        
        self.assertEqual(eastern_time, expected_time)
        self.assertEqual(eastern_time.tzinfo.utcoffset(eastern_time), datetime.timedelta(hours=-4))

    def test_convert_to_eastern_aware(self):
        """Test converting a timezone-aware timestamp to Eastern Time."""
        utc_time = pytz.utc.localize(datetime.datetime(2024, 1, 15, 14, 30)) # 2:30 PM UTC is 9:30 AM EST
        eastern_time = convert_to_eastern(utc_time)
        
        eastern = pytz.timezone('America/New_York')
        expected_time = eastern.localize(datetime.datetime(2024, 1, 15, 9, 30))

        self.assertEqual(eastern_time, expected_time)
        self.assertEqual(eastern_time.tzinfo.utcoffset(eastern_time), datetime.timedelta(hours=-5))

    def test_is_in_initial_balance(self):
        """Test checking if a timestamp is within the Initial Balance period."""
        # Time inside the IB (9:45 AM ET)
        time_in = pytz.utc.localize(datetime.datetime(2024, 7, 15, 13, 45))
        self.assertTrue(is_in_initial_balance(time_in))

        # Time outside the IB (10:30 AM ET - boundary is exclusive)
        time_out_boundary = pytz.utc.localize(datetime.datetime(2024, 7, 15, 14, 30))
        self.assertFalse(is_in_initial_balance(time_out_boundary))

        # Time outside the IB (9:00 AM ET)
        time_out_before = pytz.utc.localize(datetime.datetime(2024, 7, 15, 13, 0))
        self.assertFalse(is_in_initial_balance(time_out_before))
        
        # Test the exact start time (should be inclusive)
        time_at_start = pytz.utc.localize(datetime.datetime(2024, 7, 15, 13, 30))
        self.assertTrue(is_in_initial_balance(time_at_start))

if __name__ == '__main__':
    unittest.main()