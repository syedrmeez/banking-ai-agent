import unittest
from unittest.mock import patch, MagicMock
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import init_db, execute_query
from database.seed import seed_database
from services.banking_service import BankingService
from agent.nodes import AgentNodes
from agent.state import AgentState
from config import config

class TestDisputeWorkflow(unittest.TestCase):
    def setUp(self):
        if not config.DATABASE_URL:
            self.skipTest("DATABASE_URL not configured")
        try:
            init_db()
            seed_database()
        except Exception as e:
            self.skipTest(f"Database not available: {e}")
        self.banking_service = BankingService()
        self.nodes = AgentNodes()
    
    def test_rejection_does_not_create_dispute(self):
        """Test rejection does not create dispute record"""
        # Count disputes before
        before = execute_query("SELECT COUNT(*) as c FROM disputes", fetch_one=True)
        count_before = before['c']
        
        # Simulate rejection
        state = {
            'customer_id': 'CUST001',
            'transaction_id': 'TX1001',
            'thread_id': 'test-thread'
        }
        result = self.nodes.record_rejection(state)
        
        # Count disputes after
        after = execute_query("SELECT COUNT(*) as c FROM disputes", fetch_one=True)
        count_after = after['c']
        
        self.assertEqual(count_before, count_after)
    
    def test_approval_creates_dispute(self):
        """Test approval creates exactly one dispute"""
        before = execute_query("SELECT COUNT(*) as c FROM disputes", fetch_one=True)
        count_before = before['c']
        
        # Create dispute
        dispute, created = self.banking_service.create_dispute_request(
            'CUST001', 'TX1002', 'Unauthorized charge', 'test-request-123'
        )
        self.assertTrue(created)
        self.assertIsNotNone(dispute)
        
        after = execute_query("SELECT COUNT(*) as c FROM disputes", fetch_one=True)
        count_after = after['c']
        
        self.assertEqual(count_after, count_before + 1)
    
    def test_idempotency_prevents_duplicate_disputes(self):
        """Test resuming checkpoint doesn't create duplicate disputes"""
        request_id = 'test-idempotent-456'
        
        # Create first time
        dispute1, created1 = self.banking_service.create_dispute_request(
            'CUST001', 'TX1003', 'Duplicate test', request_id
        )
        self.assertTrue(created1)
        
        # Create again with same request_id - should not create duplicate
        dispute2, created2 = self.banking_service.create_dispute_request(
            'CUST001', 'TX1003', 'Duplicate test', request_id
        )
        self.assertFalse(created2)  # Should indicate not newly created
        self.assertEqual(dispute1['dispute_id'], dispute2['dispute_id'])
        
        # Count should be same
        disputes = execute_query(
            "SELECT * FROM disputes WHERE request_id = ?",
            (request_id,),
            fetch_all=True
        )
        self.assertEqual(len(disputes), 1)

if __name__ == '__main__':
    unittest.main()
