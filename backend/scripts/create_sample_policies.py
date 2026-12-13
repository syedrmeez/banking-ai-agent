from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import os

def create_sample_policies():
    """Generate fictional banking policy PDFs"""
    os.makedirs('../documents', exist_ok=True)
    
    policies = [
        {
            "filename": "account_opening_policy.pdf",
            "title": "DEMO Bank - Account Opening Policy",
            "content": [
                "DEMO BANK - FICTIONAL BANKING POLICY DOCUMENT",
                "",
                "Account Opening Requirements",
                "",
                "To open a new account with DEMO Bank (fictional institution), customers must provide:",
                "1. Valid government-issued photo identification",
                "2. Proof of address (utility bill or lease agreement dated within 90 days)",
                "3. Social Security Number or Taxpayer Identification Number",
                "4. Initial deposit (minimum varies by account type)",
                "",
                "Account Types:",
                "- Checking Account: No minimum balance for students, $25 minimum for adults",
                "- Savings Account: $100 minimum opening deposit required",
                "- Business Account: Additional documentation including business registration required",
                "",
                "All accounts are subject to approval. This is a fictional policy for demonstration purposes only."
            ]
        },
        {
            "filename": "debit_card_replacement_policy.pdf",
            "title": "DEMO Bank - Debit Card Replacement Policy",
            "content": [
                "DEMO BANK - FICTIONAL BANKING POLICY DOCUMENT",
                "",
                "Debit Card Replacement Policy",
                "",
                "When to Report:",
                "If your DEMO Bank debit card is lost, stolen, or damaged, report it immediately.",
                "",
                "Replacement Process:",
                "1. Report card as lost/stolen through DEMO Bank's customer service (fictional)",
                "2. Request replacement card - standard processing takes 3-5 business days",
                "3. Emergency replacement available for $15 fee with next-day delivery",
                "4. Temporary digital card available immediately upon reporting",
                "",
                "Fees:",
                "- Standard replacement: Free for first replacement per year",
                "- Expedited replacement: $15.00",
                "- Emergency same-day replacement: $25.00",
                "",
                "Liability: Report unauthorized transactions within 60 days for maximum protection.",
                "This is a fictional policy for demonstration purposes only."
            ]
        },
        {
            "filename": "transaction_dispute_policy.pdf",
            "title": "DEMO Bank - Transaction Dispute Policy",
            "content": [
                "DEMO BANK - FICTIONAL BANKING POLICY DOCUMENT",
                "",
                "Transaction Dispute Policy",
                "",
                "How to Dispute a Transaction:",
                "Customers may dispute unauthorized or incorrect transactions by:",
                "1. Contacting DEMO Bank customer service within 60 days of transaction date",
                "2. Submitting a written dispute with transaction details and reason",
                "3. Providing supporting documentation if requested",
                "",
                "Dispute Reasons (common):",
                "- Unauthorized transaction (fraud)",
                "- Transaction amount different than expected",
                "- Product/service not received",
                "- Duplicate charge",
                "- Cancelled subscription charged",
                "",
                "Investigation Process:",
                "- Disputes are acknowledged within 2 business days",
                "- Investigation typically takes 30-90 days",
                "- Temporary credit may be issued during investigation for eligible disputes",
                "- Customer must cooperate with investigation requests",
                "",
                "Important: All disputes require review and approval. This is a fictional policy for demonstration purposes only."
            ]
        },
        {
            "filename": "fees_policy.pdf",
            "title": "DEMO Bank - Fees and Charges Policy",
            "content": [
                "DEMO BANK - FICTIONAL BANKING POLICY DOCUMENT",
                "",
                "Fees and Charges Policy",
                "",
                "Account Maintenance Fees:",
                "- Checking Account: $12 monthly fee (waived with $1500 minimum balance or direct deposit)",
                "- Savings Account: $5 monthly fee (waived with $500 minimum balance)",
                "- Student Accounts: No monthly maintenance fee",
                "",
                "Transaction Fees:",
                "- Out of network ATM: $3.50 per transaction",
                "- Wire transfer (domestic): $25.00",
                "- Wire transfer (international): $45.00",
                "- Overdraft fee: $35.00 per occurrence",
                "- Non-sufficient funds fee: $35.00 per occurrence",
                "",
                "Other Fees:",
                "- Paper statement: $3.00 monthly",
                "- Card replacement (expedited): $15.00",
                "- Stop payment: $30.00",
                "- Cashier's check: $10.00",
                "",
                "Fee waivers may apply based on account type and relationship. This is a fictional policy for demonstration purposes only."
            ]
        }
    ]
    
    for policy in policies:
        doc = SimpleDocTemplate(f"../documents/{policy['filename']}", pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        story.append(Paragraph(policy['title'], styles['Title']))
        story.append(Spacer(1, 12))
        
        for line in policy['content']:
            if line == "":
                story.append(Spacer(1, 12))
            else:
                story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 6))
        
        doc.build(story)
        print(f"Created {policy['filename']}")

if __name__ == "__main__":
    create_sample_policies()
    print("All sample policy documents created (fictional data).")
