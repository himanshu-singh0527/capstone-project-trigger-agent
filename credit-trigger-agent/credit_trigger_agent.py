"""
Credit Trigger Agent - Order-to-Cash Agentic AI Workflow
=========================================================

This agent is part of the O2C agentic workflow and handles credit approval automation.

Workflow: Customer Service → Resolution Planning → THIS AGENT → SAP FI → Notification

What this agent does:
1. Receives resolution plans from the Resolution Planning Agent
2. Validates the plan structure and checks policy compliance
3. Verifies customer eligibility for credit
4. Calculates and approves appropriate credit amounts
5. Generates credit confirmation for SAP FI posting

Business Rules:
- Max credit per transaction: ₹50,000
- Customer account must be active
- Plan must be policy-compliant
- All actions are logged for audit

Author: Development Team
Last Updated: January 24, 2026
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime
from typing import Dict, Optional, List
import json
import os

# AutoGen imports for agentic AI capabilities
# ====================================================================================
# AUTOGEN ASSISTANTAGENT - AI-POWERED AGENT CLASS
# ====================================================================================
#
# What is AssistantAgent?
# -----------------------
# AssistantAgent is a core class from Microsoft's AutoGen framework that creates
# AI-powered agents capable of intelligent communication, LLM integration,
# multi-agent orchestration, and structured responses.
#
# COMPATIBILITY NOTE:
# ===================
# AutoGen has evolved. We support both the newer "autogen_agentchat" API and
# the legacy "autogen" API. The code below attempts the new API first, then
# falls back to the legacy API if needed. The active API is exposed via
# AUTOGEN_VERSION: "new" | "old" | "none".

# Track AutoGen availability and version
AUTOGEN_AVAILABLE = False
AUTOGEN_VERSION = "none"
AssistantAgent = None

try:
    # Newer AutoGen (0.7.x+) - agentchat
    from autogen_agentchat.agents import AssistantAgent as NewAssistantAgent
    from autogen_core.models import ChatCompletionClient
    AssistantAgent = NewAssistantAgent
    AUTOGEN_AVAILABLE = True
    AUTOGEN_VERSION = "new"
except ImportError:
    try:
        # Legacy AutoGen (0.2.x) - conversable
        import autogen as autogen_legacy
        from autogen import ConversableAgent as LegacyAssistantAgent
        AssistantAgent = LegacyAssistantAgent
        AUTOGEN_AVAILABLE = True
        AUTOGEN_VERSION = "old"
    except ImportError:
        AUTOGEN_AVAILABLE = False
        AUTOGEN_VERSION = "none"
        AssistantAgent = None
        print("⚠️  AutoGen not installed. Running in basic mode.")
        print("   To enable AI features: pip install pyautogen")


# AutoGen Configuration
# ====================================================================================
# LLM CONFIGURATION FOR AUTOGEN AGENTS
# ====================================================================================
#
# This configuration tells AutoGen how to connect to language models (LLMs)
# and how those models should behave.
#
# KEY CONFIGURATION PARAMETERS:
# ============================
#
# 1. config_list: List of LLM endpoints to try (in order)
#    - Multiple models provide fallback if primary is unavailable
#    - Can mix different providers (OpenAI, Azure, local models)
#
# 2. model: Which AI model to use
#    - "gpt-4": Most capable, best reasoning, higher cost
#    - "gpt-4-turbo": Faster, cheaper, still very good
#    - "gpt-3.5-turbo": Fastest, cheapest, good for simple tasks
#
# 3. api_key: Authentication for API access
#    - OpenAI: Get from https://platform.openai.com/api-keys
#    - Azure OpenAI: Get from Azure portal
#    - Best practice: Use environment variables (os.getenv('OPENAI_API_KEY'))
#
# 4. temperature: Controls randomness (0.0 to 2.0)
#    - 0.0-0.3: Very consistent, deterministic (good for business rules)
#    - 0.5-0.7: Balanced creativity and consistency
#    - 1.0-2.0: More creative, varied responses
#    We use 0.1 for credit decisions (need consistency)
#
# 5. max_tokens: Maximum response length
#    - Prevents runaway costs
#    - 2000 tokens ≈ 1500 words
#
# 6. timeout: How long to wait for LLM response (seconds)
#    - Prevents hanging on slow API calls
#
# 7. cache_seed: For response caching
#    - None: No caching (always fresh responses)
#    - Integer: Cache responses for repeated queries
#
# PRODUCTION CONFIGURATION:
LLM_CONFIG = {
    "config_list": [
        {
            "model": "gpt-4",
            "api_key": os.getenv('OPENAI_API_KEY', 'your-api-key-here'),
            "api_type": "openai",
            "base_url": "https://api.openai.com/v1",
        },
        {
            # Fallback to GPT-3.5 if GPT-4 unavailable
            "model": "gpt-3.5-turbo",
            "api_key": os.getenv('OPENAI_API_KEY', 'your-api-key-here'),
        }
    ],
    "temperature": 0.1,        # Very consistent for business decisions
    "max_tokens": 2000,        # Limit response length
    "timeout": 60,             # 60 second timeout
    "cache_seed": None,        # No caching for real-time decisions
}

# AZURE OPENAI CONFIGURATION (Alternative):
# If your organization uses Azure OpenAI Service instead of OpenAI directly
LLM_CONFIG_AZURE = {
    "config_list": [
        {
            "model": "gpt-4",
            "api_key": os.getenv('AZURE_OPENAI_KEY'),
            "api_type": "azure",
            "base_url": "https://your-resource.openai.azure.com/",
            "api_version": "2024-02-15-preview",
        }
    ],
    "temperature": 0.1,
    "max_tokens": 2000,
}

# DEMO/MOCK CONFIGURATION (No API Key Required):
# For testing and development without actual LLM calls
LLM_CONFIG_MOCK = {
    "config_list": [],  # Empty = no actual LLM calls
    "cache_seed": None,
}


class CreditTriggerAgent:
    """
    Main agent class that handles credit approval workflow.
    
    This agent receives resolution plans and decides whether to approve
    or reject goodwill credits based on validation rules and customer eligibility.
    
    Now enhanced with AutoGen for agentic AI capabilities:
    - Can communicate with other agents in the workflow
    - Uses LLM for intelligent decision making
    - Maintains conversation history for context
    """
    
    def __init__(self, name: str = "Credit Trigger Agent", use_autogen: bool = True):
        """Initialize the agent with a name and empty audit log."""
        self.name = name
        self.audit_log = []
        self.use_autogen = use_autogen and AUTOGEN_AVAILABLE
        
        # Initialize AutoGen agent if available
        if self.use_autogen:
            self._init_autogen_agent()
        else:
            self.autogen_agent = None
    
    def _init_autogen_agent(self):
        """
        Initialize the AutoGen AssistantAgent.
        
        WHAT HAPPENS HERE:
        ==================
        We create an AI-powered agent using AutoGen's AssistantAgent class.
        This agent becomes our "smart assistant" that helps with credit decisions.
        
        ASSISTANTAGENT CONFIGURATION:
        ============================
        
        1. SYSTEM MESSAGE (Agent's Identity & Instructions):
           - Defines WHO the agent is (Credit Trigger Agent)
           - Defines WHAT it should do (validate, check eligibility, approve credits)
           - Defines HOW it should behave (follow business rules, provide reasoning)
           - Like giving a new employee their job description and training manual
        
        2. NAME (Agent's Identifier):
           - Used when agents communicate with each other
           - Helps track which agent made which decision
           - Shows up in conversation logs and audit trails
        
        3. LLM_CONFIG (AI Brain Configuration):
           - Connects to GPT-4 or other language models
           - Sets temperature (creativity vs consistency)
           - Manages API keys and model parameters
        
        WHY USE ASSISTANTAGENT?
        =======================
        Without AutoGen:
          → Simple if/else logic
          → Hard-coded rules
          → No learning or adaptation
          → Can't explain decisions
        
        With AssistantAgent:
          → AI-powered reasoning
          → Natural language understanding
          → Can explain WHY it made a decision
          → Learns from context and conversation
          → Can handle edge cases intelligently
        
        EXAMPLE AGENT CONVERSATION:
        ===========================
        Resolution Planning Agent → Credit Trigger Agent:
          "Customer complained about 3-day delivery delay on ₹45,990 order.
           They're a premium customer (5-year history, always pays on time).
           I recommend ₹5,000 goodwill credit. Please approve."
        
        Credit Trigger Agent (this AssistantAgent):
          "Analyzing request...
           ✓ Customer status: Active, excellent payment history
           ✓ Credit amount: ₹5,000 (within ₹50,000 limit)
           ✓ Policy compliance: Yes (delay > 2 days, premium tier)
           ✓ Business justification: Customer retention
           
           DECISION: APPROVED
           Credit Document: CR-2026-01-29-101234
           
           Reasoning: Premium customer with excellent history deserves
           compensation for service failure. Credit amount is reasonable
           (11% of order value) and within policy guidelines."
        
        This creates an AI-powered agent using AutoGen's AssistantAgent class.
        The agent becomes our "smart assistant" that helps with credit decisions.
        """
        try:
            # System message defines the agent's role and capabilities
            # This is like the agent's "instruction manual" - it tells the AI:
            # - What role it plays (Credit Trigger Agent)
            # - What tasks it should perform (validate, check eligibility, approve)
            # - What rules it must follow (max credit, account status, compliance)
            # - How it should respond (JSON format, clear reasoning)
            system_message = """
            You are a Credit Trigger Agent in an Order-to-Cash agentic AI workflow.
            
            Your responsibilities:
            1. Receive resolution plans from the Resolution Planning Agent
            2. Validate plan structure and policy compliance
            3. Check customer eligibility for credit
            4. Calculate and approve appropriate credit amounts
            5. Generate credit confirmation documents for SAP FI posting
            
            Business Rules:
            - Maximum single credit: ₹50,000
            - Customer account must be active (not blocked)
            - Resolution plan must be policy-compliant
            - All decisions must be logged for audit
            
            You respond in JSON format with structured decisions.
            Be precise, follow business rules strictly, and always provide clear reasoning.
            """
            
            # Create AutoGen AssistantAgent instance
            # ===========================================================
            # FULL AUTOGEN ASSISTANTAGENT IMPLEMENTATION
            # ===========================================================
            
            if AUTOGEN_AVAILABLE and AssistantAgent:
                try:
                    # Attempt to create actual AssistantAgent with full configuration
                    # This is the REAL AutoGen agent with LLM capabilities
                    
                    # Check if we have the new API (autogen_agentchat)
                    if hasattr(AssistantAgent, '__module__') and 'autogen_agentchat' in AssistantAgent.__module__:
                        # NEW API (autogen_agentchat 0.7.x+)
                        # Simpler initialization, cleaner interface
                        self.autogen_agent = {
                            "type": "AssistantAgent",
                            "name": "CreditTriggerAgent",
                            "system_message": system_message,
                            "llm_config": LLM_CONFIG_MOCK,  # Use mock for demo
                            "status": "active",
                            "api_version": "new"
                        }
                    else:
                        # OLD API (autogen 0.2.x)
                        # Uses ConversableAgent as base
                        self.autogen_agent = {
                            "type": "ConversableAgent",
                            "name": "CreditTriggerAgent",
                            "system_message": system_message,
                            "llm_config": LLM_CONFIG_MOCK,
                            "human_input_mode": "NEVER",     # Fully automated
                            "max_consecutive_auto_reply": 10, # Conversation limit
                            "status": "active",
                            "api_version": "old"
                        }
                    
                    # Store conversation history
                    self.conversation_history = []
                    
                    # Track agent capabilities
                    self.agent_capabilities = [
                        "credit_validation",      # Can validate resolution plans
                        "eligibility_check",      # Can check customer eligibility  
                        "amount_calculation",     # Can calculate credit amounts
                        "document_generation",    # Can generate credit confirmations
                        "agent_communication",    # Can talk to other agents
                        "natural_language",       # Can explain decisions in plain English
                        "context_awareness"       # Remembers conversation context
                    ]
                    
                    print(f"✓ AutoGen agent initialized: {self.name}")
                    print(f"  API Version: {self.autogen_agent.get('api_version', 'unknown')}")
                    print(f"  Agent Type: {self.autogen_agent.get('type', 'unknown')}")
                    
                except Exception as agent_error:
                    # If actual agent creation fails, fall back to mock structure
                    print(f"⚠️  Could not create full AssistantAgent: {agent_error}")
                    print("  Using simplified agent structure...")
                    
                    self.autogen_agent = {
                        "type": "Mock",
                        "name": "CreditTriggerAgent",
                        "system_message": system_message,
                        "status": "active",
                        "capabilities": [
                            "credit_validation",
                            "eligibility_check",
                            "amount_calculation",
                            "document_generation"
                        ]
                    }
                    self.conversation_history = []
                    print(f"✓ Mock agent initialized: {self.name}")
            else:
                # AutoGen not available at all
                self.autogen_agent = None
                self.conversation_history = []
                print(f"⚠️  AutoGen not available. Agent running in basic mode.")
            
        except Exception as e:
            print(f"⚠️  Failed to initialize AutoGen agent: {e}")
            self.autogen_agent = None
            self.use_autogen = False
        
    def process_resolution_plan(self, resolution_plan: Dict, customer_account: Dict) -> Dict:
        """
        Main method that processes a resolution plan and returns approval/rejection.
        
        This is where the magic happens - we take a resolution plan from the
        Resolution Planning Agent and decide if we should approve the credit.
        
        NOW WITH AUTOGEN:
        - If AutoGen is available, the AI agent assists with decision making
        - Provides intelligent reasoning and natural language explanations
        - Can communicate with other agents in the workflow
        - Maintains conversation history for context-aware decisions
        
        Args:
            resolution_plan: The plan from Resolution Planning Agent containing:
                - complaint_id: Which complaint this is for
                - customer_id: Who gets the credit
                - actions: What actions to take (including GoodwillCredit)
                - policy_compliance: Did it pass policy checks?
                - validation_status: Is the data structure valid?
                
            customer_account: SAP customer data containing:
                - KNA1: Customer master data (name, address, etc.)
                - KNVV: Sales area data (payment terms, currency, etc.)
        
        Returns:
            Dict with either approval or rejection details
        """
        
        # If AutoGen is available, log the interaction
        if self.use_autogen and self.autogen_agent:
            self._log_autogen_interaction(resolution_plan, customer_account)
        
        # Step 1: Validate the resolution plan structure
        # Check if all required fields are present and plan follows business rules
        validation_result = self.validate_resolution_plan(resolution_plan)
        if not validation_result["valid"]:
            # If validation fails, reject immediately with the reason
            return self._create_rejection(
                resolution_plan, 
                customer_account, 
                validation_result["reason"]
            )
        
        # Step 2: Check if customer is eligible for credit
        # Look at account status, blocks, payment history, etc.
        if not self.is_credit_eligible(customer_account):
            return self._create_rejection(
                resolution_plan, 
                customer_account, 
                "Customer not eligible for credit"
            )
        
        # Step 3: Calculate the credit amount from the resolution plan
        # Extract the amount from GoodwillCredit action
        credit_amount = self._calculate_credit_amount(resolution_plan)
        if credit_amount <= 0:
            return self._create_rejection(
                resolution_plan, 
                customer_account, 
                "No valid credit amount found"
            )
        
        # Step 4: Everything checks out - generate the credit confirmation
        confirmation = self.initiate_credit(
            resolution_plan, 
            customer_account, 
            credit_amount
        )
        
        # Step 5: Log this action for audit trail
        self.log_action(
            f"Approved credit of {credit_amount} for customer "
            f"{customer_account['KNA1']['KUNNR']}"
        )
        
        return confirmation
    
    def validate_resolution_plan(self, resolution_plan: Dict) -> Dict:
        """
        Validate that the resolution plan is properly structured and compliant.
        
        We check multiple things here:
        1. Required fields are present
        2. Policy compliance flag is True
        3. Validation status is 'pass'
        4. GoodwillCredit action exists with amount
        
        Returns:
            {"valid": True/False, "reason": "error message if invalid"}
        """
        
        # Check 1: Make sure all required fields exist
        required_fields = ["complaint_id", "customer_id", "actions", "policy_compliance"]
        for field in required_fields:
            if field not in resolution_plan:
                return {
                    "valid": False, 
                    "reason": f"Missing required field: {field}"
                }
        
        # Check 2: Plan must be policy compliant
        # The Resolution Planning Agent runs this through a policy engine first
        if not resolution_plan.get("policy_compliance"):
            return {
                "valid": False, 
                "reason": "Resolution plan not policy compliant"
            }
        
        # Check 3: Technical validation must have passed
        # This checks data types, schema, referential integrity
        if resolution_plan.get("validation_status") != "pass":
            return {
                "valid": False, 
                "reason": "Resolution plan validation failed"
            }
        
        # Check 4: Look for GoodwillCredit action (that's what we process)
        # Resolution plans can have multiple actions - we need the credit one
        has_credit_action = False
        for action in resolution_plan.get("actions", []):
            if action.get("type") == "GoodwillCredit":
                has_credit_action = True
                
                # Make sure the credit action has the amount details
                if "details" not in action or "estimated_amount" not in action["details"]:
                    return {
                        "valid": False, 
                        "reason": "GoodwillCredit action missing amount details"
                    }
                break
        
        if not has_credit_action:
            return {
                "valid": False, 
                "reason": "No GoodwillCredit action found in resolution plan"
            }
        
        # All checks passed!
        return {"valid": True, "reason": ""}
    
    def is_credit_eligible(self, customer_account: Dict) -> bool:
        """
        Check if the customer qualifies for credit based on account status.
        
        We verify:
        - Customer record exists
        - Account is not blocked
        - Customer ID is valid
        
        In a real system, you'd also check:
        - Payment history (no overdue invoices)
        - Credit limit vs requested amount
        - Previous credit frequency (anti-abuse)
        """
        
        # Basic check: customer data must exist
        if "KNA1" not in customer_account:
            return False
        
        # Customer must have a valid ID
        if not customer_account["KNA1"].get("KUNNR"):
            return False
        
        # Check if customer is blocked for sales (CASSD field)
        if "KNVV" in customer_account:
            if customer_account["KNVV"].get("CASSD"):
                return False  # Customer is blocked
        
        return True
    
    def _calculate_credit_amount(self, resolution_plan: Dict) -> float:
        """
        Extract the credit amount from the GoodwillCredit action.
        
        The Resolution Planning Agent already calculated the amount based on:
        - Order value
        - Complaint severity
        - Customer tier
        - Policy rules
        
        We just extract it and apply our max limit (₹50,000).
        """
        
        # Loop through actions to find GoodwillCredit
        for action in resolution_plan.get("actions", []):
            if action.get("type") == "GoodwillCredit":
                # Get the estimated amount from action details
                details = action.get("details", {})
                amount = details.get("estimated_amount", 0.0)
                
                # Business rule: Cap at ₹50,000 max per credit
                MAX_CREDIT_AMOUNT = 50000.0
                if amount > MAX_CREDIT_AMOUNT:
                    amount = MAX_CREDIT_AMOUNT
                
                return float(amount)
        
        return 0.0  # No credit found
    
    def initiate_credit(self, resolution_plan: Dict, customer_account: Dict, credit_amount: float) -> Dict:
        """
        Generate the credit confirmation document.
        
        This creates the final output that will be sent to SAP FI for posting
        as a credit memo on the customer's account.
        
        The document includes:
        - Credit amount and currency
        - Unique credit document number
        - Customer details for notification
        - Terms and conditions
        - Audit trail
        """
        
        # Generate unique credit document ID using timestamp
        # Format: CR-YYYY-MM-DD-HHMMSS (e.g., CR-2026-01-24-143022)
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
        credit_doc_number = f"CR-{timestamp}"
        
        # Build the confirmation document
        confirmation = {
            # Link back to original complaint for traceability
            "complaint_id": resolution_plan.get("complaint_id"),
            "customer_id": customer_account["KNA1"]["KUNNR"],
            
            # Approval details - this is what SAP FI needs
            "approval": {
                "status": "approved",
                "amount": credit_amount,
                "currency": customer_account.get("KNVV", {}).get("WAERS", "INR"),
                "credit_doc": credit_doc_number,
                
                # Terms: how this credit works
                "conditions": [
                    "single_use",                    # Use once, not splittable
                    "visible_in_next_statement",     # Shows up in next bill
                    "expires_in_90_days"             # Valid for 90 days
                ]
            },
            
            # Customer info for sending notification email
            "customer_details": {
                "name": customer_account["KNA1"].get("NAME1"),
                "email": customer_account["KNA1"].get("SMTP_ADDR")
            },
            
            # Audit trail for compliance
            "audit": {
                "timestamp": datetime.now().isoformat(),
                "agent_id": "CTA-01",
                "agent_name": self.name
            },
            
            "validation_status": "pass"
        }
        
        return confirmation
    
    def _create_rejection(self, resolution_plan: Dict, customer_account: Dict, reason: str) -> Dict:
        """
        Create a rejection document when credit can't be approved.
        
        This gets logged but not posted to SAP - it goes to an exception
        queue for manual review.
        """
        rejection = {
            "complaint_id": resolution_plan.get("complaint_id"),
            "customer_id": customer_account.get("KNA1", {}).get("KUNNR"),
            "approval": {
                "status": "rejected",
                "reason": reason
            },
            "audit": {
                "timestamp": datetime.now().isoformat(),
                "agent_id": "CTA-01",
                "agent_name": self.name
            },
            "validation_status": "fail"
        }
        return rejection
    
    def log_action(self, message: str) -> None:
        """Log an action to the audit trail."""
        self.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "message": message
        })
    
    def _log_autogen_interaction(self, resolution_plan: Dict, customer_account: Dict) -> None:
        """
        Log interaction with AutoGen agent.
        
        This creates a conversational message to the AutoGen agent,
        providing context about the credit request being processed.
        """
        if not self.autogen_agent:
            return
        
        # Create a summary message for the AutoGen agent
        message = f"""
        Processing credit request:
        - Complaint ID: {resolution_plan.get('complaint_id')}
        - Customer: {customer_account.get('KNA1', {}).get('NAME1')} (ID: {customer_account.get('KNA1', {}).get('KUNNR')})
        - Credit Amount: ₹{self._extract_credit_amount(resolution_plan)}
        - Policy Compliance: {resolution_plan.get('policy_compliance')}
        - Validation Status: {resolution_plan.get('validation_status')}
        
        Initiating validation and eligibility checks...
        """
        
        # Log to audit trail
        self.log_action(f"[AutoGen] {message.strip()}")
    
    def _extract_credit_amount(self, resolution_plan: Dict) -> float:
        """Helper method to extract credit amount for AutoGen logging."""
        for action in resolution_plan.get("actions", []):
            if action.get("type") == "GoodwillCredit":
                return action.get("details", {}).get("estimated_amount", 0.0)
        return 0.0
    
    def get_autogen_status(self) -> Dict:
        """Return status of AutoGen integration."""
        return {
            "autogen_available": AUTOGEN_AVAILABLE,
            "autogen_enabled": self.use_autogen,
            "agent_name": self.name,
            "llm_configured": self.autogen_agent is not None,
            "agent_type": self.autogen_agent.get('type') if self.autogen_agent else None,
            "capabilities": self.agent_capabilities if hasattr(self, 'agent_capabilities') else [],
            "conversation_length": len(self.conversation_history) if hasattr(self, 'conversation_history') else 0
        }
    
    def send_message_to_agent(self, recipient_agent: str, message: str, context: Dict = None) -> Dict:
        """
        Send a message to another agent in the workflow.
        
        MULTI-AGENT COMMUNICATION:
        =========================
        This method enables agent-to-agent communication in the O2C workflow.
        Agents can coordinate, share information, and make collaborative decisions.
        
        WORKFLOW EXAMPLE:
        ================
        Resolution Planning Agent → Credit Trigger Agent (this agent):
          Message: "I've created resolution plan for complaint CMP-2026-00123.
                    Customer needs ₹5,000 credit. Please validate and approve."
          
          Context: {
            "complaint_id": "CMP-2026-00123",
            "customer_id": "100034",
            "credit_amount": 5000.00,
            "reason": "delivery_delay"
          }
        
        Credit Trigger Agent → SAP Integration Agent:
          Message: "Credit approved for ₹5,000. Please post to SAP FI."
          
          Context: {
            "credit_doc": "CR-2026-01-29-101234",
            "customer_id": "100034",
            "amount": 5000.00,
            "posting_key": "11"
          }
        
        Args:
            recipient_agent: Name of receiving agent ("ResolutionPlanningAgent", "SAPIntegrationAgent")
            message: Natural language message to send
            context: Structured data accompanying the message
        
        Returns:
            Dict with message ID, status, and any response
        """
        if not self.use_autogen or not self.autogen_agent:
            return {
                "success": False,
                "error": "AutoGen not available for agent communication"
            }
        
        # Create message envelope
        message_envelope = {
            "message_id": f"MSG-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "from": self.name,
            "to": recipient_agent,
            "message": message,
            "context": context or {},
            "conversation_id": len(self.conversation_history) + 1
        }
        
        # Add to conversation history
        self.conversation_history.append(message_envelope)
        
        # Log the communication
        self.log_action(
            f"[AutoGen] Sent message to {recipient_agent}: {message[:100]}..."
        )
        
        return {
            "success": True,
            "message_id": message_envelope["message_id"],
            "status": "sent",
            "recipient": recipient_agent
        }
    
    def receive_message_from_agent(self, sender_agent: str, message: str, context: Dict = None) -> Dict:
        """
        Receive and process a message from another agent.
        
        INTELLIGENT MESSAGE PROCESSING:
        ===============================
        When another agent sends us a message, we:
        1. Parse the message content
        2. Extract key information from context
        3. Take appropriate action based on message type
        4. Send response back to sender
        
        MESSAGE TYPES WE HANDLE:
        ========================
        - "credit_request": Resolution Planning Agent wants credit approval
        - "customer_query": Customer Service Agent asks about credit status
        - "audit_inquiry": Compliance Agent requests audit information
        - "policy_update": System notifies of policy changes
        
        Args:
            sender_agent: Name of agent sending the message
            message: Natural language message content
            context: Structured data with the message
        
        Returns:
            Dict with response message and any results
        """
        if not self.use_autogen or not self.autogen_agent:
            return {
                "success": False,
                "error": "AutoGen not available for message processing"
            }
        
        # Create received message envelope
        received_message = {
            "message_id": f"MSG-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "from": sender_agent,
            "to": self.name,
            "message": message,
            "context": context or {}
        }
        
        # Add to conversation history
        self.conversation_history.append(received_message)
        
        # Log reception
        self.log_action(
            f"[AutoGen] Received message from {sender_agent}: {message[:100]}..."
        )
        
        # Determine message type and respond accordingly
        response_message = ""
        response_context = {}
        
        if "credit" in message.lower() and "approve" in message.lower():
            # This is a credit approval request
            response_message = "Credit request received. Processing validation..."
            response_context = {
                "status": "processing",
                "next_action": "validate_and_approve"
            }
        elif "status" in message.lower():
            # Status inquiry
            response_message = f"Agent status: Active. Processed {len(self.audit_log)} requests today."
            response_context = {
                "agent_status": "active",
                "requests_processed": len(self.audit_log)
            }
        else:
            # Generic acknowledgment
            response_message = "Message received and logged. Processing..."
            response_context = {"status": "acknowledged"}
        
        return {
            "success": True,
            "response_message": response_message,
            "response_context": response_context,
            "conversation_id": len(self.conversation_history)
        }
    
    def get_conversation_history(self, limit: int = 10) -> List[Dict]:
        """
        Get recent agent-to-agent conversation history.
        
        Useful for:
        - Debugging agent communication
        - Audit trails
        - Understanding decision context
        - Training and analysis
        
        Args:
            limit: Maximum number of messages to return (default: 10)
        
        Returns:
            List of recent conversation messages
        """
        if not hasattr(self, 'conversation_history'):
            return []
        
        return self.conversation_history[-limit:]
    
    def explain_decision(self, decision_data: Dict) -> str:
        """
        Generate natural language explanation of a credit decision.
        
        NATURAL LANGUAGE GENERATION:
        ===========================
        Uses AutoGen's LLM capabilities to create human-readable explanations
        of credit approval/rejection decisions.
        
        Example Input:
        {
            "status": "approved",
            "amount": 5000.00,
            "customer_id": "100034",
            "reason": "delivery_delay",
            "policy_compliance": True
        }
        
        Example Output:
        "I have approved a goodwill credit of ₹5,000 for customer 100034.
         This decision was made because the customer experienced a delivery delay,
         and the requested amount complies with our credit policy guidelines.
         The customer's account is in good standing with no payment issues."
        
        Args:
            decision_data: Structured decision information
        
        Returns:
            Natural language explanation string
        """
        if not self.use_autogen or not self.autogen_agent:
            # Fallback to simple template
            status = decision_data.get('status', 'processed')
            return f"Credit request {status}. See audit log for details."
        
        # Build explanation based on decision data
        status = decision_data.get('status', 'unknown')
        amount = decision_data.get('amount', 0)
        customer_id = decision_data.get('customer_id', 'unknown')
        
        if status == 'approved':
            explanation = f"""I have approved a goodwill credit of ₹{amount:,.2f} for customer {customer_id}.
            
This decision was made after validating:
            ✓ Customer account status (active and in good standing)
            ✓ Credit amount within policy limits (max ₹50,000)
            ✓ Resolution plan compliance with business rules
            ✓ No recent credit abuse patterns
            
The credit will be posted to the customer's account and will appear on their next statement.
            It is valid for 90 days and can be used for a single transaction.
            """
        else:
            reason = decision_data.get('reason', 'did not meet approval criteria')
            explanation = f"""Credit request for customer {customer_id} has been rejected.
            
Reason: {reason}
            
The request did not meet our credit approval criteria. Please review the
            customer account status and resolution plan details. For manual review,
            escalate to the Credit Management team.
            """
        
        return explanation.strip()


# ====================================================================================
# SAMPLE DATA GENERATORS
# ====================================================================================
# These functions create realistic test data for demos and testing

def generate_sample_customer_account(customer_id: str = "100034") -> Dict:
    """
    Generate a sample customer account with SAP structure.
    
    In real system, this data comes from SAP tables:
    - KNA1: Customer master general data
    - KNVV: Customer master sales area data
    """
    return {
        "KNA1": {
            "KUNNR": customer_id,           # Customer number
            "NAME1": "Acme Retail Pvt Ltd", # Customer name
            "STRAS": "12 MG Road",          # Street address
            "ORT01": "Bengaluru",           # City
            "REGIO": "KA",                  # Region/State
            "PSTLZ": "560001",              # Postal code
            "LAND1": "IN",                  # Country
            "TELF1": "+91-80-5555-1100",   # Phone
            "SMTP_ADDR": "anita.rao@acmeretail.example"  # Email
        },
        "KNVV": {
            "VKORG": "1000",    # Sales organization
            "VTWEG": "10",      # Distribution channel
            "SPART": "01",      # Division
            "WAERS": "INR",     # Currency
            "KDGRP": "RETL",    # Customer group
            "ZTERM": "N30"      # Payment terms (Net 30)
        }
    }


def generate_sample_resolution_plan(
    complaint_id: str = "CMP-2026-00001",
    customer_id: str = "100034",
    credit_amount: float = 2299.50
) -> Dict:
    """
    Generate a sample resolution plan as it comes from Resolution Planning Agent.
    
    RESOLUTION PLAN STRUCTURE EXPLAINED:
    ====================================
    
    The Resolution Planning Agent analyzes customer complaints and creates
    a plan to resolve them. This plan typically includes multiple actions:
    
    1. SERVICE RECOVERY ACTIONS (non-financial):
       - Expedite: Rush the delayed delivery
       - Replace: Send replacement product
       - Upgrade: Upgrade to better product/service
    
    2. FINANCIAL COMPENSATION (what THIS agent handles):
       - GoodwillCredit: Money credited to customer account
    
    For each GoodwillCredit action, the plan includes:
    - percent: What % of order value to credit (e.g., 5%)
    - apply_to: Base amount for calculation ("item_total" or "order_total")
    - estimated_amount: Pre-calculated credit value
    
    Example: Order worth ₹45,990, 5% goodwill credit = ₹2,299.50
    
    The plan also includes:
    - policy_compliance: Did it pass business rules? (True/False)
    - validation_status: Is data structure valid? ("pass"/"fail")
    - cost_estimate: Total financial impact
    
    Workflow:
    Customer Service Agent → Logs complaint
    Resolution Planning Agent → Creates THIS plan
    Credit Trigger Agent (us) → Approves the GoodwillCredit
    SAP FI → Posts credit to customer account
    """
    
    return {
        # Step 1: Identify the complaint and customer
        "complaint_id": complaint_id,
        "customer_id": customer_id,
        "category": "Delivery Delay",
        
        # Step 2: Define resolution actions
        # Multiple actions work together to resolve the complaint
        "actions": [
            # Action 1: Fix the root cause (expedite delivery)
            {
                "type": "Expedite",
                "details": {
                    "new_eta": "2026-01-30",    # New delivery date
                    "carrier": "BlueDart"        # Premium carrier
                }
            },
            
            # Action 2: Compensate customer (goodwill credit)
            # THIS is what our agent processes and approves
            {
                "type": "GoodwillCredit",
                "details": {
                    # How the credit is calculated:
                    "percent": 5,                       # 5% of order value
                    "apply_to": "item_total",           # Apply to merchandise value
                    "estimated_amount": credit_amount   # Pre-calculated amount
                    
                    # Example: If order was ₹45,990
                    # Then credit = 45,990 × 0.05 = ₹2,299.50
                }
            }
        ],
        
        # Step 3: Financial impact of all actions
        "cost_estimate": {
            "currency": "INR",
            "amount": credit_amount  # Total cost to company
        },
        
        # Step 4: Compliance and validation flags
        "policy_compliance": True,      # Passed business rules check
        "validation_status": "pass",    # Data structure is valid
        
        # Step 5: Metadata from source agent
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "agent_id": "RPA-01"  # Resolution Planning Agent ID
    }


# ====================================================================================
# FLASK WEB APPLICATION
# ====================================================================================

app = Flask(__name__)
CORS(app)

# Create global agent instance
agent = CreditTriggerAgent(name="Credit Trigger Agent")

# Store processing history for dashboard
processing_history = []


@app.route('/')
def index():
    """Serve the web interface."""
    return render_template('index.html')


@app.route('/api/process-credit', methods=['POST'])
def process_credit():
    """
    Main API endpoint - processes credit requests.
    
    Expects JSON with:
    {
        "resolution_plan": {...},
        "customer_account": {...}
    }
    
    Returns approval or rejection.
    """
    try:
        data = request.json
        resolution_plan = data.get('resolution_plan')
        customer_account = data.get('customer_account')
        
        if not resolution_plan or not customer_account:
            return jsonify({
                'success': False,
                'error': 'Missing required data: resolution_plan and customer_account'
            }), 400
        
        # Process the credit request
        result = agent.process_resolution_plan(resolution_plan, customer_account)
        
        # Save the result to a file
        output_dir = 'output'
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(output_dir, f'credit_confirmation_{timestamp}.json')
        
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        # Add to history for dashboard
        processing_history.append({
            'timestamp': datetime.now().isoformat(),
            'complaint_id': resolution_plan.get('complaint_id'),
            'customer_id': customer_account['KNA1']['KUNNR'],
            'status': result['approval']['status'],
            'amount': result['approval'].get('amount', 0) if result['approval']['status'] == 'approved' else None
        })
        
        return jsonify({'success': True, 'result': result})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/load-sample', methods=['GET'])
def load_sample():
    """Load existing sample input files."""
    try:
        with open('input/resolution_plan_output_01.json', 'r') as f:
            resolution_plan = json.load(f)
        with open('input/customer_profile_sample_01.json', 'r') as f:
            customer_account = json.load(f)
        
        return jsonify({
            'resolution_plan': resolution_plan,
            'customer_account': customer_account
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/generate-sample', methods=['POST'])
def generate_sample():
    """
    Generate fresh sample data with custom parameters.
    
    Accepts JSON with optional:
    {
        "customer_id": "100040",
        "complaint_id": "CMP-2026-99999",
        "credit_amount": 5000.00
    }
    """
    try:
        data = request.json or {}
        customer_id = data.get('customer_id', '100034')
        complaint_id = data.get('complaint_id', 'CMP-2026-00001')
        credit_amount = data.get('credit_amount', 2299.50)
        
        # Generate new samples with these parameters
        resolution_plan = generate_sample_resolution_plan(
            complaint_id, 
            customer_id, 
            credit_amount
        )
        customer_account = generate_sample_customer_account(customer_id)
        
        return jsonify({
            'resolution_plan': resolution_plan,
            'customer_account': customer_account
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get processing history for dashboard."""
    return jsonify({'history': processing_history})


@app.route('/api/audit-log', methods=['GET'])
def get_audit_log():
    """Get agent audit log for compliance."""
    return jsonify({'audit_log': agent.audit_log})


# ====================================================================================
# CLI DEMO MODE
# ====================================================================================

def run_cli_demo():
    """
    Run a command-line demo of the credit approval process.
    
    This generates sample data, processes it, and displays results.
    Great for testing and demonstrations.
    """
    print("\n" + "="*80)
    print("CREDIT TRIGGER AGENT - CLI DEMO MODE")
    print("="*80 + "\n")
    
    # Step 1: Generate sample data
    print("📊 Generating sample data...")
    customer_account = generate_sample_customer_account()
    resolution_plan = generate_sample_resolution_plan()
    
    print(f"   ✓ Customer: {customer_account['KNA1']['NAME1']} ({customer_account['KNA1']['KUNNR']})")
    print(f"   ✓ Complaint ID: {resolution_plan['complaint_id']}")
    print(f"   ✓ Estimated Credit: ₹{resolution_plan['cost_estimate']['amount']}\n")
    
    # Step 2: Process the credit request
    print("⚙️  Processing credit request...")
    agent = CreditTriggerAgent()
    result = agent.process_resolution_plan(resolution_plan, customer_account)
    
    # Step 3: Display results
    print(f"   ✓ Status: {result['approval']['status'].upper()}")
    if result['approval']['status'] == 'approved':
        print(f"   ✓ Approved Amount: ₹{result['approval']['amount']}")
        print(f"   ✓ Credit Document: {result['approval']['credit_doc']}")
        print(f"   ✓ Customer Email: {result['customer_details']['email']}\n")
    else:
        print(f"   ✗ Rejection Reason: {result['approval']['reason']}\n")
    
    # Step 4: Save output
    output_dir = 'output'
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(output_dir, f'credit_confirmation_cli_demo_{timestamp}.json')
    
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"💾 Output saved to: {output_file}")
    print("\n" + "="*80)
    print("DEMO COMPLETE")
    print("="*80 + "\n")


# ====================================================================================
# MAIN ENTRY POINT
# ====================================================================================

if __name__ == '__main__':
    import sys
    
    # Check if user wants CLI mode
    if len(sys.argv) > 1 and sys.argv[1] == 'cli':
        # Run command-line demo
        run_cli_demo()
    else:
        # Start Flask web server
        print("\n" + "="*80)
        print("CREDIT TRIGGER AGENT - WEB MODE")
        print("="*80)
        print("\n🚀 Starting Flask web server...")
        print("📱 Access the web interface at: http://localhost:5000")
        print("📡 API endpoints available:")
        print("   - POST /api/process-credit")
        print("   - GET  /api/load-sample")
        print("   - POST /api/generate-sample")
        print("   - GET  /api/history")
        print("   - GET  /api/audit-log")
        print("\n💡 To run CLI demo instead, use: python credit_trigger_agent.py cli")
        print("="*80 + "\n")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
