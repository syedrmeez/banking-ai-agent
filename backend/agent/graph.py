from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command
from agent.state import AgentState
from agent.nodes import AgentNodes
from config import config
import psycopg
import os

class BankingAgentGraph:
    def __init__(self):
        self.nodes = AgentNodes()
        self.graph = self.build_graph()
        self.conn = None
    
    def build_graph(self):
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("classify_request", self.nodes.classify_request)
        workflow.add_node("retrieve_documents", self.nodes.retrieve_documents)
        workflow.add_node("generate_grounded_answer", self.nodes.generate_grounded_answer)
        workflow.add_node("verify_answer", self.nodes.verify_answer)
        workflow.add_node("validate_customer", self.nodes.validate_customer)
        workflow.add_node("call_account_tool", self.nodes.call_account_tool)
        workflow.add_node("format_result", self.nodes.format_result)
        workflow.add_node("validate_customer_and_transaction", self.nodes.validate_customer_and_transaction)
        workflow.add_node("retrieve_dispute_policy", self.nodes.retrieve_dispute_policy)
        workflow.add_node("prepare_dispute_request", self.nodes.prepare_dispute_request)
        workflow.add_node("human_review_interrupt", self.nodes.human_review_interrupt)
        workflow.add_node("validate_approval_and_request", self.nodes.validate_approval_and_request)
        workflow.add_node("create_dispute_in_database", self.nodes.create_dispute_in_database)
        workflow.add_node("record_rejection", self.nodes.record_rejection)
        workflow.add_node("write_audit_log", self.nodes.write_audit_log)
        workflow.add_node("final_response", self.nodes.final_response)
        workflow.add_node("unknown_request", self.nodes.unknown_request)
        workflow.add_node("handle_error", self.nodes.handle_error)
        
        # Start
        workflow.add_edge(START, "classify_request")
        
        # Route based on intent
        def route_after_classify(state: AgentState):
            intent = state.get('intent', 'unknown')
            if state.get('error_message'):
                return "handle_error"
            return intent
        
        workflow.add_conditional_edges(
            "classify_request",
            route_after_classify,
            {
                "banking_faq": "retrieve_documents",
                "account_summary": "validate_customer",
                "transaction_history": "validate_customer",
                "transaction_details": "validate_customer",
                "transaction_dispute": "validate_customer_and_transaction",
                "unknown": "unknown_request"
            }
        )
        
        # FAQ route
        workflow.add_edge("retrieve_documents", "generate_grounded_answer")
        workflow.add_edge("generate_grounded_answer", "verify_answer")
        workflow.add_edge("verify_answer", END)
        
        # Account routes
        def route_if_error(next_node):
            def route(state: AgentState):
                return "handle_error" if state.get('error_message') else next_node
            return route
        
        workflow.add_conditional_edges(
            "validate_customer",
            route_if_error("call_account_tool"),
            {"handle_error": "handle_error", "call_account_tool": "call_account_tool"}
        )
        workflow.add_conditional_edges(
            "call_account_tool",
            route_if_error("format_result"),
            {"handle_error": "handle_error", "format_result": "format_result"}
        )
        workflow.add_edge("format_result", END)
        
        # Dispute route
        workflow.add_conditional_edges(
            "validate_customer_and_transaction",
            route_if_error("retrieve_dispute_policy"),
            {"handle_error": "handle_error", "retrieve_dispute_policy": "retrieve_dispute_policy"}
        )
        workflow.add_edge("retrieve_dispute_policy", "prepare_dispute_request")
        workflow.add_edge("prepare_dispute_request", "human_review_interrupt")
        workflow.add_edge("human_review_interrupt", "validate_approval_and_request")
        
        def route_after_approval(state: AgentState):
            decision = state.get('approval_decision')
            if decision == 'approve' or decision == 'edit':
                return "approve"
            elif decision == 'reject':
                return "reject"
            return "reject"
        
        workflow.add_conditional_edges(
            "validate_approval_and_request",
            route_after_approval,
            {
                "approve": "create_dispute_in_database",
                "reject": "record_rejection"
            }
        )
        
        workflow.add_edge("create_dispute_in_database", "final_response")
        workflow.add_edge("record_rejection", "final_response")
        workflow.add_edge("final_response", END)
        workflow.add_edge("unknown_request", END)
        workflow.add_edge("handle_error", END)
        
        return workflow
    
    def get_checkpointer(self):
        db_url = config.DATABASE_URL
        if not db_url:
            raise ValueError("DATABASE_URL not set for Postgres checkpointer")
        self.conn = psycopg.connect(db_url, autocommit=True)
        checkpointer = PostgresSaver(self.conn)
        checkpointer.setup()
        return checkpointer
    
    def compile(self):
        checkpointer = self.get_checkpointer()
        return self.graph.compile(checkpointer=checkpointer)

    def close(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

class GraphRunner:
    """Runs the graph with a fresh Postgres connection per invocation.

    Neon closes idle connections, so a long-lived checkpointer connection can
    become unusable while the API is running.
    """

    def invoke(self, input, config=None):
        builder = BankingAgentGraph()
        graph = builder.compile()
        try:
            return graph.invoke(input, config=config)
        finally:
            builder.close()

app_graph = GraphRunner()
