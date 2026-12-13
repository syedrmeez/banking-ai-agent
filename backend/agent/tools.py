from services.banking_service import BankingService
from rag.retrieval import RAGRetriever
from services.gemini_service import GeminiService

# Initialize services
banking_service = BankingService()
rag_retriever = RAGRetriever()
gemini_service = GeminiService()

# Tool functions for agent
def get_account_summary_tool(customer_id):
    """Get account summary for customer"""
    return banking_service.get_account_summary(customer_id)

def get_transaction_history_tool(customer_id, limit=10):
    """Get transaction history for customer"""
    return banking_service.get_transaction_history(customer_id, limit)

def get_transaction_details_tool(customer_id, transaction_id):
    """Get transaction details for customer"""
    return banking_service.get_transaction_details(customer_id, transaction_id)

def get_dispute_policy_tool(question="dispute policy"):
    """Get dispute policy using RAG"""
    docs = rag_retriever.retrieve(question, top_k=3)
    return docs

def create_dispute_request_tool(customer_id, transaction_id, reason, request_id=None):
    """Create dispute request (only after approval)"""
    return banking_service.create_dispute_request(customer_id, transaction_id, reason, request_id)
