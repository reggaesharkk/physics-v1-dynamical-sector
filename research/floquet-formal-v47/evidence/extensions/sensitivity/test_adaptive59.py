"""Boundary checks for the adaptive scheduler's memory admission."""
import unittest

from run_wide_adaptive59 import admission


class AdmissionTests(unittest.TestCase):
    def test_first_worker_reserves_headroom(self):
        self.assertFalse(admission(3295, 0, 2))
        self.assertTrue(admission(3296, 0, 2))

    def test_second_worker_accounts_for_active_worker(self):
        self.assertFalse(admission(5695, 1, 2))
        self.assertTrue(admission(5696, 1, 2))

    def test_worker_limit(self):
        self.assertFalse(admission(65536, 2, 2))

    def test_invalid_active_counts(self):
        for active in (-1, 3):
            with self.assertRaises(ValueError): admission(65536, active, 2)


if __name__ == '__main__': unittest.main()
