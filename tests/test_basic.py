import unittest
from src.models import CustomerKYC, Transaction
from src.analysis import detect_structuring, detect_rapid_movement
from src.utils import mask_pii

class TestSARGenerator(unittest.TestCase):
    def test_pii_masking(self):
        text = "My SSN is 123-45-6789 and email is test@example.com."
        masked = mask_pii(text)
        self.assertIn("[REDACTED_SSN]", masked)
        self.assertIn("[REDACTED_EMAIL]", masked)
        self.assertNotIn("123-45-6789", masked)

    def test_structuring_detection(self):
        # Create dummy transactions
        txs = [
            {"date": "2023-01-01", "amount": 9500.0, "transaction_type": "Cash Deposit"},
            {"date": "2023-01-02", "amount": 9500.0, "transaction_type": "Cash Deposit"},
            {"date": "2023-01-05", "amount": 100.0, "transaction_type": "Wire"}, # Irrelevant
        ]
        flags = detect_structuring(txs)
        self.assertTrue(any("Potential Structuring" in f for f in flags))

    def test_rapid_movement_detection(self):
        txs = [
            {"date": "2023-01-01T10:00:00", "amount": 6000.0, "transaction_type": "Wire"},
            {"date": "2023-01-01T14:00:00", "amount": 6000.0, "transaction_type": "Wire"},
        ]
        flags = detect_rapid_movement(txs)
        self.assertTrue(any("Rapid Movement" in f for f in flags))

if __name__ == '__main__':
    unittest.main()
