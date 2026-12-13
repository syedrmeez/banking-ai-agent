from database.db import init_db, execute_query
from datetime import datetime, timedelta

def seed_database():
    """Seed database with fictional data"""
    init_db()
    
    # Clear existing data (order matters due to FKs)
    execute_query("DELETE FROM audit_logs")
    execute_query("DELETE FROM disputes")
    execute_query("DELETE FROM transactions")
    execute_query("DELETE FROM accounts")
    execute_query("DELETE FROM customers")
    
    # Create fictional customers
    customers = [
        ("CUST001", "Alice", "Johnson", "alice.johnson@example.demo", "555-0101"),
        ("CUST002", "Bob", "Smith", "bob.smith@example.demo", "555-0102"),
        ("CUST003", "Carol", "Davis", "carol.davis@example.demo", "555-0103"),
    ]
    
    for c in customers:
        execute_query(
            "INSERT INTO customers (customer_id, first_name, last_name, email, phone) VALUES (%s, %s, %s, %s, %s)",
            c
        )
    
    # Create accounts
    accounts = [
        ("ACC001", "CUST001", "Checking", 2500.75, "USD"),
        ("ACC002", "CUST001", "Savings", 15000.50, "USD"),
        ("ACC003", "CUST002", "Checking", 3200.25, "USD"),
        ("ACC004", "CUST003", "Checking", 1800.40, "USD"),
        ("ACC005", "CUST003", "Savings", 8500.00, "USD"),
    ]
    
    for a in accounts:
        execute_query(
            "INSERT INTO accounts (account_id, customer_id, account_type, balance, currency) VALUES (%s, %s, %s, %s, %s)",
            a
        )
    
    # Create transactions
    transactions = [
        ("TX1001", "ACC001", "CUST001", "debit", 45.67, "Grocery Store Purchase", "FreshMart", (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1002", "ACC001", "CUST001", "debit", 120.99, "Online Purchase", "ShopNow", (datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1003", "ACC001", "CUST001", "credit", 2500.00, "Salary Deposit", "EmployerCo", (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1004", "ACC002", "CUST001", "debit", 500.00, "Transfer to Checking", "Internal Transfer", (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1005", "ACC003", "CUST002", "debit", 75.50, "Coffee Shop", "BeanBrew", (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1006", "ACC003", "CUST002", "debit", 200.00, "Gas Station", "FuelMax", (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1007", "ACC004", "CUST003", "debit", 89.99, "Subscription", "StreamFlix", (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
        ("TX1008", "ACC004", "CUST003", "debit", 150.25, "Restaurant", "FoodPlace", (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S'), "completed"),
    ]
    
    for t in transactions:
        execute_query(
            "INSERT INTO transactions (transaction_id, account_id, customer_id, transaction_type, amount, description, merchant, transaction_date, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            t
        )
    
    print("Database seeded with fictional data on Neon/Postgres:")
    print(f"  - {len(customers)} customers")
    print(f"  - {len(accounts)} accounts") 
    print(f"  - {len(transactions)} transactions")
    print("  - All data clearly labeled as DEMO/FICTIONAL")

if __name__ == "__main__":
    seed_database()
