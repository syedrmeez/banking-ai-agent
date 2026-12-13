import unittest
from unittest.mock import patch, MagicMock
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import init_db, execute_query
from database.seed import seed_database
from services.banking_service import BankingService
from config import config

class TestDatabase(unittest.TestCase):
    def setUp(self):
        if not config.DATABASE_URL:
            self.skipTest("DATABASE_URL not configured")
        # Use actual test
        try:
            init_db()
            seed_database()
        except Exception as e:
            self.skipTest(f"Database not available: {e}")
        self.banking_service = BankingService()
    
    def test_database_initialization(self):
        """Test database initializes with schema"""
        customers = execute_query("SELECT * FROM customers", fetch_all=True)
        self.assertGreater(len(customers), 0)
    
    def test_sample_data_seeding(self):
        """Test sample data is seeded"""
        customers = execute_query("SELECT * FROM customers", fetch_all=True)
        self.assertEqual(len(customers), 3)
        
        accounts = execute_query("SELECT * FROM accounts", fetch_all=True)
        self.assertGreater(len(accounts), 0)
        
        transactions = execute_query("SELECT * FROM transactions", fetch_all=True)
        self.assertGreater(len(transactions), 0)
    
    def test_customer_ownership_validation(self):
        """Test customer can only access their own data"""
        # CUST001's transaction
        tx = self.banking_service.get_transaction_details("CUST001", "TX1001")
        self.assertIsNotNone(tx)
        
        # CUST002 trying to access CUST001's transaction - should fail
        tx_wrong = self.banking_service.get_transaction_details("CUST002", "TX1001")
        self.assertIsNone(tx_wrong)
    
    def test_verify_transaction_ownership(self):
        """Test transaction ownership verification"""
        self.assertTrue(self.banking_service.verify_transaction_ownership("CUST001", "TX1001"))
        self.assertFalse(self.banking_service.verify_transaction_ownership("CUST002", "TX1001"))
    
    def test_different_customer_cannot_access_other_transactions(self):
        """Test cross-customer access is blocked"""
        history_cust1 = self.banking_service.get_transaction_history("CUST001")
        history_cust2 = self.banking_service.get_transaction_history("CUST002")
        
        # Ensure no overlap in transactions
        cust1_tx_ids = [t['transaction_id'] for t in history_cust1]
        cust2_tx_ids = [t['transaction_id'] for t in history_cust2]
        self.assertEqual(len(set(cust1_tx_ids) & set(cust2_tx_ids)), 0)

if __name__ == '__main__':
    unittest.main()
