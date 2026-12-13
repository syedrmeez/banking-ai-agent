from database.db import execute_query
from datetime import datetime

class BankingService:
    def get_customer(self, customer_id):
        """Get customer details with ownership validation"""
        return execute_query(
            "SELECT * FROM customers WHERE customer_id = ?",
            (customer_id,),
            fetch_one=True
        )
    
    def get_all_customers(self):
        """Get all customers (for demo selector)"""
        return execute_query("SELECT * FROM customers ORDER BY customer_id", fetch_all=True)
    
    def get_account_summary(self, customer_id):
        """Get account summary for a customer - verifies ownership"""
        accounts = execute_query(
            "SELECT * FROM accounts WHERE customer_id = ?",
            (customer_id,),
            fetch_all=True
        )
        total_balance = sum(a['balance'] for a in accounts) if accounts else 0.0
        return {
            'customer_id': customer_id,
            'accounts': accounts,
            'total_balance': round(total_balance, 2),
            'account_count': len(accounts)
        }
    
    def get_transaction_history(self, customer_id, limit=10):
        """Get transaction history for a customer - verifies ownership"""
        transactions = execute_query(
            """SELECT t.*, a.account_type 
               FROM transactions t 
               JOIN accounts a ON t.account_id = a.account_id 
               WHERE t.customer_id = ? 
               ORDER BY t.transaction_date DESC 
               LIMIT ?""",
            (customer_id, limit),
            fetch_all=True
        )
        return transactions
    
    def get_transaction_details(self, customer_id, transaction_id):
        """Get transaction details - verifies ownership"""
        transaction = execute_query(
            """SELECT t.*, a.account_type 
               FROM transactions t 
               JOIN accounts a ON t.account_id = a.account_id 
               WHERE t.customer_id = ? AND t.transaction_id = ?""",
            (customer_id, transaction_id),
            fetch_one=True
        )
        return transaction
    
    def verify_transaction_ownership(self, customer_id, transaction_id):
        """Verify transaction belongs to customer"""
        result = execute_query(
            "SELECT 1 FROM transactions WHERE customer_id = ? AND transaction_id = ?",
            (customer_id, transaction_id),
            fetch_one=True
        )
        return result is not None
    
    def create_dispute_request(self, customer_id, transaction_id, reason, request_id=None):
        """Create dispute request - only after approval (called by graph)"""
        import uuid
        if request_id is None:
            request_id = str(uuid.uuid4())
        
        # Check for existing dispute with same request_id (idempotency)
        existing = execute_query(
            "SELECT * FROM disputes WHERE request_id = ?",
            (request_id,),
            fetch_one=True
        )
        if existing:
            return existing, False  # Already exists, not newly created
        
        # Get transaction details
        tx = self.get_transaction_details(customer_id, transaction_id)
        if not tx:
            raise ValueError("Transaction not found or does not belong to customer")
        
        dispute_id = f"DISP{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"
        
        execute_query(
            """INSERT INTO disputes (dispute_id, customer_id, transaction_id, account_id, reason, amount, status, request_id)
               VALUES (?, ?, ?, ?, ?, ?, 'submitted', ?)""",
            (dispute_id, customer_id, transaction_id, tx['account_id'], reason, tx['amount'], request_id)
        )
        
        created = execute_query(
            "SELECT * FROM disputes WHERE dispute_id = ?",
            (dispute_id,),
            fetch_one=True
        )
        return created, True
    
    def get_disputes(self, customer_id=None):
        """Get disputes"""
        if customer_id:
            return execute_query(
                """SELECT d.*, t.description, t.merchant, t.transaction_date
                   FROM disputes d
                   JOIN transactions t ON d.transaction_id = t.transaction_id
                   WHERE d.customer_id = ?
                   ORDER BY d.requested_at DESC""",
                (customer_id,),
                fetch_all=True
            )
        else:
            return execute_query(
                """SELECT d.*, t.description, t.merchant, t.transaction_date
                   FROM disputes d
                   JOIN transactions t ON d.transaction_id = t.transaction_id
                   ORDER BY d.requested_at DESC""",
                fetch_all=True
            )
    
    def log_audit(self, customer_id, action, details, thread_id=None):
        """Log audit event"""
        execute_query(
            "INSERT INTO audit_logs (customer_id, action, details, thread_id) VALUES (?, ?, ?, ?)",
            (customer_id, action, details, thread_id)
        )
    
    def get_audit_logs(self, limit=50):
        """Get audit logs"""
        return execute_query(
            "SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?",
            (limit,),
            fetch_all=True
        )
