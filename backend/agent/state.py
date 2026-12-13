from typing import TypedDict, Annotated, List, Dict, Any, Optional
import operator

class AgentState(TypedDict, total=False):
    # Input
    question: str
    customer_id: str
    thread_id: str
    
    # Classification & Routing
    intent: str  # banking_faq, account_summary, transaction_history, transaction_details, transaction_dispute, unknown
    
    # RAG
    retrieved_docs: List[Dict[str, Any]]
    sources: List[tuple]
    
    # Account/Transaction
    account_summary: Dict[str, Any]
    transactions: List[Dict[str, Any]]
    transaction_details: Dict[str, Any]
    
    # Dispute workflow
    transaction_id: Optional[str]
    dispute_reason: Optional[str]
    dispute_policy_docs: List[Dict[str, Any]]
    proposed_dispute: Dict[str, Any]
    approval_decision: Optional[str]  # approve, reject, edit
    edited_dispute: Optional[Dict[str, Any]]
    request_id: Optional[str]
    
    # Response
    final_response: str
    error_message: str
    
    # Workflow tracking
    workflow_status: str
    messages: Annotated[List[str], operator.add]
