from google import genai
from google.genai import types
from config import config

class GeminiService:
    def __init__(self):
        self.api_key = config.GEMINI_API_KEY
        self.model = config.GEMINI_MODEL
        self.client = None
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Warning: Could not initialize Gemini client: {e}")
    
    def is_available(self):
        return self.client is not None and self.api_key != ""
    
    def generate_answer(self, question, context_docs):
        """Generate answer grounded in retrieved context"""
        if not self.is_available():
            return "Error: Gemini API key not configured. Please set GEMINI_API_KEY in .env file.", []
        
        # Build context
        context = "\n\n".join([
            f"[Source: {doc['filename']}, Page {doc['page']}]\n{doc['text']}"
            for doc in context_docs
        ])
        
        if not context.strip():
            return "I don't have sufficient information in the available documents to answer this question. The available documents do not contain enough relevant information.", []
        
        prompt = f"""You are a helpful banking assistant for a DEMO/FICTIONAL bank. 
Answer the question using ONLY the information provided in the context below. 
Do not use prior knowledge. Do not invent policies or procedures.
If the context does not contain enough information to answer, say so clearly.

Context:
{context}

Question: {question}

Answer:"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            answer = response.text
            sources = [(doc['filename'], doc['page']) for doc in context_docs]
            return answer, sources
        except Exception as e:
            return f"Error generating response: {str(e)}", []
    
    def classify_request(self, question):
        """Classify user request into categories"""
        if not self.is_available():
            # Fallback to simple keyword classification
            q_lower = question.lower()
            if any(word in q_lower for word in ['dispute', 'report', 'unauthorized']):
                return 'transaction_dispute'
            elif any(word in q_lower for word in ['balance', 'account summary', 'my account']):
                return 'account_summary'
            elif any(word in q_lower for word in ['transaction history', 'transactions', 'statement']):
                return 'transaction_history'
            elif any(word in q_lower for word in ['transaction details', 'details of']):
                return 'transaction_details'
            elif any(word in q_lower for word in ['policy', 'open account', 'open a', 'card replacement', 'fee', 'document', 'require']):
                return 'banking_faq'
            return 'unknown'
        
        prompt = f"""Classify the following banking request into ONE of these categories:
- banking_faq: Questions about policies, procedures, how to do things
- account_summary: Requests to view account balance/summary
- transaction_history: Requests to view list of transactions
- transaction_details: Requests for details of a specific transaction
- transaction_dispute: Requests to dispute a transaction
- unknown: Cannot be classified

Question: {question}

Return only the category name, nothing else."""
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            category = response.text.strip().lower().replace('-', '_')
            valid = ['banking_faq', 'account_summary', 'transaction_history', 
                    'transaction_details', 'transaction_dispute', 'unknown']
            return category if category in valid else 'unknown'
        except Exception:
            # Fallback
            q_lower = question.lower()
            if any(word in q_lower for word in ['dispute']):
                return 'transaction_dispute'
            elif any(word in q_lower for word in ['balance', 'summary']):
                return 'account_summary'
            elif any(word in q_lower for word in ['history', 'transactions']):
                return 'transaction_history'
            elif any(word in q_lower for word in ['policy']):
                return 'banking_faq'
            return 'unknown'
    
    def extract_dispute_info(self, question):
        """Extract transaction ID and reason from dispute request"""
        if not self.is_available():
            # Simple extraction
            import re
            tx_match = re.search(r'TX\d+', question, re.IGNORECASE)
            tx_id = tx_match.group(0).upper() if tx_match else None
            return {'transaction_id': tx_id, 'reason': question}
        
        prompt = f"""Extract information from this dispute request:
Question: {question}

Return in this format:
TRANSACTION_ID: <TX followed by numbers or NONE>
REASON: <brief reason>

If transaction ID not found, use NONE."""
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            text = response.text
            import re
            tx_match = re.search(r'TRANSACTION_ID:\s*(\S+)', text)
            reason_match = re.search(r'REASON:\s*(.+)', text, re.DOTALL)
            tx_id = tx_match.group(1).strip() if tx_match and tx_match.group(1).strip() != 'NONE' else None
            reason = reason_match.group(1).strip() if reason_match else question
            return {'transaction_id': tx_id, 'reason': reason}
        except Exception:
            import re
            tx_match = re.search(r'TX\d+', question, re.IGNORECASE)
            tx_id = tx_match.group(0).upper() if tx_match else None
            return {'transaction_id': tx_id, 'reason': question}
