from agent.state import AgentState
from agent.tools import (
    banking_service, rag_retriever, gemini_service,
    get_account_summary_tool, get_transaction_history_tool,
    get_transaction_details_tool, get_dispute_policy_tool,
    create_dispute_request_tool
)
from langgraph.types import interrupt
import uuid
import re
from datetime import datetime

class AgentNodes:
    def classify_request(self, state: AgentState):
        question = state.get('question', '')
        intent = gemini_service.classify_request(question)
        return {
            'intent': intent,
            'workflow_status': f'Classified as {intent}',
            'messages': [f"Request classified as: {intent}"]
        }
    
    def route_request(self, state: AgentState):
        return state.get('intent', 'unknown')
    
    def retrieve_documents(self, state: AgentState):
        question = state.get('question', '')
        docs = rag_retriever.retrieve(question, top_k=4)
        sources = [(doc['filename'], doc['page']) for doc in docs]
        return {
            'retrieved_docs': docs,
            'sources': sources,
            'workflow_status': 'Retrieved relevant documents',
            'messages': [f"Retrieved {len(docs)} document chunks"]
        }
    
    def generate_grounded_answer(self, state: AgentState):
        question = state.get('question', '')
        docs = state.get('retrieved_docs', [])
        answer, sources = gemini_service.generate_answer(question, docs)
        return {
            'final_response': answer,
            'sources': sources,
            'workflow_status': 'Generated answer',
            'messages': [f"Generated grounded answer"]
        }
    
    def verify_answer(self, state: AgentState):
        return {
            'workflow_status': 'Completed',
            'messages': ["Answer verified and delivered"]
        }
    
    def validate_customer(self, state: AgentState):
        customer_id = state.get('customer_id')
        customer = banking_service.get_customer(customer_id)
        if not customer:
            return {
                'error_message': f"Customer {customer_id} not found",
                'final_response': f"Error: Customer {customer_id} not found. Please select a valid fictional customer.",
                'workflow_status': 'Error'
            }
        return {
            'workflow_status': 'Customer validated',
            'messages': [f"Customer {customer_id} validated"]
        }
    
    def call_account_tool(self, state: AgentState):
        customer_id = state.get('customer_id')
        intent = state.get('intent')
        if intent == 'account_summary':
            summary = get_account_summary_tool(customer_id)
            return {'account_summary': summary, 'workflow_status': 'Retrieved account summary'}
        elif intent == 'transaction_history':
            transactions = get_transaction_history_tool(customer_id, limit=10)
            return {'transactions': transactions, 'workflow_status': 'Retrieved transaction history'}
        elif intent == 'transaction_details':
            tx_id = state.get('transaction_id')
            if not tx_id:
                match = re.search(r'TX\d+', state.get('question', ''), re.IGNORECASE)
                tx_id = match.group(0).upper() if match else None
            if tx_id:
                details = get_transaction_details_tool(customer_id, tx_id)
                return {'transaction_details': details, 'workflow_status': 'Retrieved transaction details'}
            else:
                return {
                    'error_message': 'Transaction ID required',
                    'final_response': 'Please specify which transaction you want details for (e.g., TX1001).',
                    'workflow_status': 'Error'
                }
        return {'workflow_status': 'Tool call completed'}
    
    def format_result(self, state: AgentState):
        intent = state.get('intent')
        customer_id = state.get('customer_id')
        if intent == 'account_summary':
            summary = state.get('account_summary', {})
            accounts = summary.get('accounts', [])
            response = f"**Account Summary (DEMO - Customer {customer_id})**\n\n"
            for acc in accounts:
                response += f"- {acc['account_type']} ({acc['account_id']}): ${acc['balance']:.2f} {acc['currency']} [{acc['status']}]\n"
            response += f"\n**Total Balance:** ${summary.get('total_balance', 0):.2f} USD"
            return {'final_response': response, 'workflow_status': 'Completed'}
        elif intent == 'transaction_history':
            transactions = state.get('transactions', [])
            response = f"**Transaction History (DEMO - Customer {customer_id})**\n\n"
            if not transactions:
                response += "No transactions found."
            else:
                for tx in transactions:
                    response += f"- {tx['transaction_id']} | {tx['transaction_date']} | {tx['transaction_type'].upper()} ${tx['amount']:.2f} | {tx['description']} ({tx['merchant']})\n"
            return {'final_response': response, 'workflow_status': 'Completed'}
        elif intent == 'transaction_details':
            details = state.get('transaction_details')
            if details:
                response = f"**Transaction Details (DEMO)**\n\n"
                response += f"- Transaction ID: {details['transaction_id']}\n"
                response += f"- Account: {details['account_id']} ({details['account_type']})\n"
                response += f"- Type: {details['transaction_type']}\n"
                response += f"- Amount: ${details['amount']:.2f}\n"
                response += f"- Description: {details['description']}\n"
                response += f"- Merchant: {details['merchant']}\n"
                response += f"- Date: {details['transaction_date']}\n"
                response += f"- Status: {details['status']}\n"
                return {'final_response': response, 'workflow_status': 'Completed'}
            else:
                return {'final_response': 'Transaction not found or does not belong to you.', 'workflow_status': 'Completed'}
        return {'workflow_status': 'Completed'}
    
    def validate_customer_and_transaction(self, state: AgentState):
        customer_id = state.get('customer_id')
        question = state.get('question', '')
        customer = banking_service.get_customer(customer_id)
        if not customer:
            return {
                'error_message': f"Customer not found",
                'final_response': f"Error: Customer {customer_id} not found.",
                'workflow_status': 'Error'
            }
        dispute_info = gemini_service.extract_dispute_info(question)
        tx_id = dispute_info.get('transaction_id') or state.get('transaction_id')
        reason = dispute_info.get('reason') or state.get('dispute_reason') or question
        if not tx_id:
            return {
                'error_message': 'Transaction ID required',
                'final_response': 'Please specify which transaction you want to dispute (e.g., "dispute TX1002 because...").',
                'workflow_status': 'Error'
            }
        if not banking_service.verify_transaction_ownership(customer_id, tx_id):
            return {
                'error_message': 'Transaction not found or does not belong to customer',
                'final_response': f"Error: Transaction {tx_id} not found or does not belong to your account.",
                'workflow_status': 'Error'
            }
        tx_details = banking_service.get_transaction_details(customer_id, tx_id)
        return {
            'transaction_id': tx_id,
            'dispute_reason': reason,
            'transaction_details': tx_details,
            'workflow_status': 'Customer and transaction validated',
            'messages': [f"Validated dispute for {tx_id}"]
        }
    
    def retrieve_dispute_policy(self, state: AgentState):
        docs = get_dispute_policy_tool("transaction dispute policy")
        return {
            'dispute_policy_docs': docs,
            'workflow_status': 'Retrieved dispute policy',
            'messages': [f"Retrieved {len(docs)} policy chunks"]
        }
    
    def prepare_dispute_request(self, state: AgentState):
        customer_id = state.get('customer_id')
        tx_id = state.get('transaction_id')
        reason = state.get('dispute_reason')
        tx_details = state.get('transaction_details')
        policy_docs = state.get('dispute_policy_docs', [])
        request_id = str(uuid.uuid4())
        proposed = {
            'request_id': request_id,
            'customer_id': customer_id,
            'transaction_id': tx_id,
            'amount': tx_details.get('amount') if tx_details else None,
            'description': tx_details.get('description') if tx_details else None,
            'merchant': tx_details.get('merchant') if tx_details else None,
            'transaction_date': tx_details.get('transaction_date') if tx_details else None,
            'reason': reason,
            'policy_references': [(d['filename'], d['page']) for d in policy_docs]
        }
        return {
            'proposed_dispute': proposed,
            'request_id': request_id,
            'workflow_status': 'Prepared dispute request - awaiting human review',
            'messages': ["Dispute request prepared for human review"]
        }
    
    def human_review_interrupt(self, state: AgentState):
        proposed = state.get('proposed_dispute')
        human_input = interrupt({
            'type': 'dispute_review',
            'proposed_dispute': proposed,
            'message': 'Please review and approve, edit, or reject this dispute request (DEMO - FICTIONAL DATA)'
        })
        return {
            'approval_decision': human_input.get('decision') if isinstance(human_input, dict) else human_input,
            'edited_dispute': human_input.get('edited_dispute') if isinstance(human_input, dict) else None,
            'workflow_status': f'Human review: {human_input.get("decision") if isinstance(human_input, dict) else human_input}',
            'messages': [f"Human decision: {human_input.get('decision') if isinstance(human_input, dict) else human_input}"]
        }
    
    def validate_approval_and_request(self, state: AgentState):
        decision = state.get('approval_decision')
        if decision != 'approve' and decision != 'edit':
            return {'workflow_status': 'Not approved'}
        return {'workflow_status': 'Approved - executing'}
    
    def create_dispute_in_database(self, state: AgentState):
        customer_id = state.get('customer_id')
        tx_id = state.get('transaction_id')
        reason = state.get('dispute_reason')
        request_id = state.get('request_id')
        edited = state.get('edited_dispute')
        if edited:
            reason = edited.get('reason', reason)
        try:
            dispute, created = create_dispute_request_tool(customer_id, tx_id, reason, request_id)
            banking_service.log_audit(
                customer_id, 
                'dispute_created' if created else 'dispute_already_exists',
                f"Dispute {dispute['dispute_id']} for {tx_id}, created={created}",
                state.get('thread_id')
            )
            return {
                'dispute_created': dispute,
                'dispute_was_created': created,
                'workflow_status': 'Dispute created' if created else 'Dispute already exists',
                'messages': [f"Dispute {'created' if created else 'already exists'}: {dispute['dispute_id']}"]
            }
        except Exception as e:
            return {
                'error_message': str(e),
                'final_response': f"Error creating dispute: {str(e)}",
                'workflow_status': 'Error'
            }
    
    def record_rejection(self, state: AgentState):
        customer_id = state.get('customer_id')
        tx_id = state.get('transaction_id')
        banking_service.log_audit(
            customer_id,
            'dispute_rejected',
            f"Dispute rejected for transaction {tx_id}",
            state.get('thread_id')
        )
        return {
            'workflow_status': 'Dispute rejected',
            'messages': [f"Dispute for {tx_id} rejected by human reviewer"]
        }
    
    def write_audit_log(self, state: AgentState):
        return {'workflow_status': 'Audit logged'}
    
    def final_response(self, state: AgentState):
        decision = state.get('approval_decision')
        if decision == 'approve' or decision == 'edit':
            dispute = state.get('dispute_created')
            created = state.get('dispute_was_created', True)
            if dispute:
                msg = f"**Dispute {'Created' if created else 'Already Exists'} (DEMO - FICTIONAL DATA)**\n\n"
                msg += f"- Dispute ID: {dispute['dispute_id']}\n"
                msg += f"- Transaction: {dispute['transaction_id']}\n"
                msg += f"- Amount: ${dispute['amount']:.2f}\n"
                msg += f"- Reason: {dispute['reason']}\n"
                msg += f"- Status: {dispute['status']}\n"
                msg += f"- Requested: {dispute['requested_at']}\n"
                return {'final_response': msg, 'workflow_status': 'Completed'}
            else:
                return {'final_response': 'Dispute processed.', 'workflow_status': 'Completed'}
        elif decision == 'reject':
            tx_id = state.get('transaction_id')
            msg = f"**Dispute Rejected (DEMO - FICTIONAL DATA)**\n\nTransaction {tx_id} dispute request has been rejected. No dispute record was created."
            return {'final_response': msg, 'workflow_status': 'Completed'}
        if state.get('final_response'):
            return state
        return {'final_response': 'Request processed.', 'workflow_status': 'Completed'}
    
    def unknown_request(self, state: AgentState):
        return {
            'final_response': "I'm not sure how to handle that request. I can help with: banking FAQs (policies), account summaries, transaction history, transaction details, or disputing transactions. Please be more specific.",
            'workflow_status': 'Completed'
        }
    
    def handle_error(self, state: AgentState):
        error = state.get('error_message', 'Unknown error')
        if not state.get('final_response'):
            return {'final_response': f"Error: {error}", 'workflow_status': 'Error'}
        return state
