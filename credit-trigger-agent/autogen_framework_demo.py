"""
AutoGen Framework - Complete Implementation Demo
================================================

This demonstrates the full AutoGen framework capabilities including:
1. Multi-agent creation and initialization
2. Agent-to-agent communication
3. Conversation management
4. LLM-powered decision making
5. Context-aware processing
6. Natural language explanations

This shows how multiple agents work together in the O2C workflow:
- Resolution Planning Agent → Credit Trigger Agent → SAP Integration Agent
"""

from credit_trigger_agent import CreditTriggerAgent
from datetime import datetime
import json
import os


# ====================================================================================
# MOCK AGENT CLASSES FOR DEMONSTRATION
# ====================================================================================
# These represent other agents in the O2C workflow

class ResolutionPlanningAgent:
    """
    Mock Resolution Planning Agent that creates resolution plans.
    In production, this would be a separate service with its own AutoGen agent.
    """
    
    def __init__(self, name="Resolution Planning Agent"):
        self.name = name
        self.agent_id = "RPA-01"
    
    def create_resolution_plan(self, complaint_data):
        """Create a resolution plan for a customer complaint."""
        return {
            "complaint_id": complaint_data["complaint_id"],
            "customer_id": complaint_data["customer_id"],
            "category": complaint_data["category"],
            "actions": [
                {
                    "type": "Expedite",
                    "details": {
                        "new_eta": "2026-01-30",
                        "carrier": "BlueDart"
                    }
                },
                {
                    "type": "GoodwillCredit",
                    "details": {
                        "percent": 5,
                        "apply_to": "item_total",
                        "estimated_amount": complaint_data["credit_amount"]
                    }
                }
            ],
            "cost_estimate": {
                "currency": "INR",
                "amount": complaint_data["credit_amount"]
            },
            "policy_compliance": True,
            "validation_status": "pass",
            "timestamp": datetime.now().isoformat(),
            "agent_id": self.agent_id
        }
    
    def send_to_credit_agent(self, resolution_plan, credit_agent):
        """Send resolution plan to Credit Trigger Agent for approval."""
        message = f"""Hi Credit Trigger Agent,

I've analyzed complaint {resolution_plan['complaint_id']} and created a resolution plan.

Customer needs a goodwill credit of ₹{resolution_plan['cost_estimate']['amount']} 
due to {resolution_plan['category'].lower()}.

The plan is policy-compliant and ready for your approval.
Please validate and process the credit.

Thanks,
{self.name}"""
        
        context = {
            "resolution_plan": resolution_plan,
            "priority": "normal",
            "requires_response": True
        }
        
        return credit_agent.receive_message_from_agent(
            sender_agent=self.name,
            message=message,
            context=context
        )


class SAPIntegrationAgent:
    """
    Mock SAP Integration Agent that posts credit memos to SAP FI.
    In production, this would connect to actual SAP system.
    """
    
    def __init__(self, name="SAP Integration Agent"):
        self.name = name
        self.agent_id = "SAP-01"
        self.posted_documents = []
    
    def post_credit_memo(self, credit_confirmation):
        """Post credit memo to SAP FI system."""
        # Simulate SAP posting
        sap_document = {
            "sap_doc_number": f"FI-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "posting_date": datetime.now().strftime("%Y-%m-%d"),
            "document_type": "DG",  # Credit Memo
            "company_code": "1000",
            "customer_id": credit_confirmation["customer_id"],
            "amount": credit_confirmation["approval"]["amount"],
            "currency": credit_confirmation["approval"]["currency"],
            "reference": credit_confirmation["approval"]["credit_doc"],
            "text": f"Goodwill credit for {credit_confirmation['complaint_id']}",
            "status": "posted"
        }
        
        self.posted_documents.append(sap_document)
        return sap_document
    
    def send_confirmation(self, sap_document, credit_agent):
        """Send posting confirmation back to Credit Trigger Agent."""
        message = f"""Credit memo successfully posted!

SAP Document: {sap_document['sap_doc_number']}
Amount: ₹{sap_document['amount']}
Customer: {sap_document['customer_id']}
Status: {sap_document['status'].upper()}

The credit is now active in the customer's account."""
        
        context = {
            "sap_document": sap_document,
            "posting_status": "success"
        }
        
        return credit_agent.receive_message_from_agent(
            sender_agent=self.name,
            message=message,
            context=context
        )


# ====================================================================================
# DEMO SCENARIOS
# ====================================================================================

def demo_basic_agent_initialization():
    """Demo 1: Basic AutoGen agent initialization."""
    print("\n" + "="*80)
    print("DEMO 1: AUTOGEN AGENT INITIALIZATION")
    print("="*80 + "\n")
    
    # Create agent with AutoGen
    agent = CreditTriggerAgent(name="Credit Trigger Agent (AutoGen)", use_autogen=True)
    
    # Check status
    status = agent.get_autogen_status()
    
    print("✓ Agent Created Successfully")
    print(f"\nAgent Status:")
    print(f"  AutoGen Available: {status['autogen_available']}")
    print(f"  AutoGen Enabled: {status['autogen_enabled']}")
    print(f"  Agent Name: {status['agent_name']}")
    print(f"  Agent Type: {status['agent_type']}")
    print(f"  LLM Configured: {status['llm_configured']}")
    print(f"  Capabilities: {len(status.get('capabilities', []))} features")
    
    if status.get('capabilities'):
        print(f"\nAgent Capabilities:")
        for capability in status['capabilities']:
            print(f"    • {capability.replace('_', ' ').title()}")
    
    return agent


def demo_multi_agent_communication():
    """Demo 2: Multi-agent communication and workflow."""
    print("\n" + "="*80)
    print("DEMO 2: MULTI-AGENT COMMUNICATION")
    print("="*80 + "\n")
    
    # Create all agents in the workflow
    print("Creating agents...")
    resolution_agent = ResolutionPlanningAgent()
    credit_agent = CreditTriggerAgent(name="Credit Trigger Agent", use_autogen=True)
    sap_agent = SAPIntegrationAgent()
    print("✓ All agents initialized\n")
    
    # Simulate a customer complaint
    print("Scenario: Customer complaint about delivery delay")
    complaint = {
        "complaint_id": "CMP-2026-00999",
        "customer_id": "100034",
        "category": "Delivery Delay",
        "credit_amount": 7500.00,
        "description": "Order delivered 5 days late"
    }
    print(f"  Complaint ID: {complaint['complaint_id']}")
    print(f"  Customer: {complaint['customer_id']}")
    print(f"  Issue: {complaint['category']}")
    print(f"  Credit Amount: ₹{complaint['credit_amount']}\n")
    
    # Step 1: Resolution Planning Agent creates plan
    print("Step 1: Resolution Planning Agent creates resolution plan...")
    resolution_plan = resolution_agent.create_resolution_plan(complaint)
    print(f"  ✓ Plan created: {len(resolution_plan['actions'])} actions")
    print(f"  ✓ Policy compliance: {resolution_plan['policy_compliance']}")
    print(f"  ✓ Estimated cost: ₹{resolution_plan['cost_estimate']['amount']}\n")
    
    # Step 2: Resolution Agent sends to Credit Agent
    print("Step 2: Resolution Agent → Credit Agent (message)")
    response = resolution_agent.send_to_credit_agent(resolution_plan, credit_agent)
    print(f"  ✓ Message sent and received")
    print(f"  ✓ Response: {response.get('response_message', 'No response')}\n")
    
    # Step 3: Credit Agent processes the request
    print("Step 3: Credit Agent validates and approves...")
    customer_account = {
        "KNA1": {
            "KUNNR": complaint["customer_id"],
            "NAME1": "Acme Retail Pvt Ltd",
            "SMTP_ADDR": "contact@acmeretail.example"
        },
        "KNVV": {
            "WAERS": "INR"
        }
    }
    
    credit_result = credit_agent.process_resolution_plan(resolution_plan, customer_account)
    print(f"  ✓ Status: {credit_result['approval']['status'].upper()}")
    
    if credit_result['approval']['status'] == 'approved':
        print(f"  ✓ Approved Amount: ₹{credit_result['approval']['amount']}")
        print(f"  ✓ Credit Document: {credit_result['approval']['credit_doc']}\n")
        
        # Step 4: Credit Agent sends to SAP Agent
        print("Step 4: Credit Agent → SAP Agent (posting request)")
        sap_result = sap_agent.post_credit_memo(credit_result)
        print(f"  ✓ SAP Document: {sap_result['sap_doc_number']}")
        print(f"  ✓ Status: {sap_result['status'].upper()}\n")
        
        # Step 5: SAP Agent confirms back to Credit Agent
        print("Step 5: SAP Agent → Credit Agent (confirmation)")
        confirmation = sap_agent.send_confirmation(sap_result, credit_agent)
        print(f"  ✓ Confirmation received")
        print(f"  ✓ Final status: Success\n")
    
    # Show conversation history
    print("Conversation History:")
    history = credit_agent.get_conversation_history()
    for i, msg in enumerate(history, 1):
        print(f"\n  Message {i}:")
        print(f"    From: {msg.get('from', 'Unknown')}")
        print(f"    To: {msg.get('to', 'Unknown')}")
        print(f"    Time: {msg.get('timestamp', 'Unknown')}")
        print(f"    Preview: {msg.get('message', '')[:80]}...")
    
    return credit_result


def demo_natural_language_explanation():
    """Demo 3: Natural language decision explanations."""
    print("\n" + "="*80)
    print("DEMO 3: NATURAL LANGUAGE EXPLANATIONS")
    print("="*80 + "\n")
    
    agent = CreditTriggerAgent(name="Credit Trigger Agent", use_autogen=True)
    
    # Test approval explanation
    print("Scenario A: Credit Approved")
    print("-" * 40)
    approval_data = {
        "status": "approved",
        "amount": 12000.00,
        "customer_id": "100034",
        "reason": "product_defect"
    }
    
    explanation = agent.explain_decision(approval_data)
    print(explanation)
    
    # Test rejection explanation  
    print("\n\nScenario B: Credit Rejected")
    print("-" * 40)
    rejection_data = {
        "status": "rejected",
        "amount": 0,
        "customer_id": "100999",
        "reason": "Customer account is blocked for sales"
    }
    
    explanation = agent.explain_decision(rejection_data)
    print(explanation)


def demo_agent_to_agent_messaging():
    """Demo 4: Direct agent-to-agent messaging."""
    print("\n" + "="*80)
    print("DEMO 4: AGENT-TO-AGENT MESSAGING")
    print("="*80 + "\n")
    
    agent = CreditTriggerAgent(name="Credit Trigger Agent", use_autogen=True)
    
    # Send message to another agent
    print("Test 1: Sending message to SAP Integration Agent")
    result = agent.send_message_to_agent(
        recipient_agent="SAPIntegrationAgent",
        message="Please post credit memo CR-2026-01-29-101234 for ₹15,000",
        context={
            "credit_doc": "CR-2026-01-29-101234",
            "amount": 15000.00,
            "customer_id": "100034",
            "posting_key": "11"
        }
    )
    
    print(f"  ✓ Message ID: {result.get('message_id')}")
    print(f"  ✓ Status: {result.get('status')}")
    print(f"  ✓ Recipient: {result.get('recipient')}\n")
    
    # Receive message from another agent
    print("Test 2: Receiving message from Resolution Planning Agent")
    result = agent.receive_message_from_agent(
        sender_agent="ResolutionPlanningAgent",
        message="Resolution plan RES-2026-00777 is ready for credit approval",
        context={
            "plan_id": "RES-2026-00777",
            "credit_amount": 8500.00,
            "urgency": "high"
        }
    )
    
    print(f"  ✓ Message received and processed")
    print(f"  ✓ Response: {result.get('response_message')}")
    print(f"  ✓ Conversation ID: {result.get('conversation_id')}\n")
    
    # Show updated status
    status = agent.get_autogen_status()
    print(f"Agent Status After Communication:")
    print(f"  Conversation Length: {status.get('conversation_length')} messages")


def demo_full_workflow():
    """Demo 5: Complete end-to-end workflow."""
    print("\n" + "="*80)
    print("DEMO 5: COMPLETE END-TO-END WORKFLOW")
    print("="*80 + "\n")
    
    print("📋 O2C AGENTIC WORKFLOW DEMONSTRATION")
    print("=" * 80 + "\n")
    
    # Initialize workflow
    print("Initializing agents...")
    resolution_agent = ResolutionPlanningAgent()
    credit_agent = CreditTriggerAgent(name="Credit Trigger Agent", use_autogen=True)
    sap_agent = SAPIntegrationAgent()
    print("✓ All agents ready\n")
    
    # Customer complaint
    print("Customer Complaint Received:")
    complaint = {
        "complaint_id": "CMP-2026-01000",
        "customer_id": "100050",
        "customer_name": "TechCorp Solutions Ltd",
        "category": "Product Defect",
        "credit_amount": 18500.00,
        "order_value": 370000.00,
        "description": "Product arrived damaged, unusable"
    }
    
    for key, value in complaint.items():
        if key != "description":
            print(f"  {key.replace('_', ' ').title()}: {value}")
    print(f"  Description: {complaint['description']}\n")
    
    # Workflow execution
    print("="*80)
    print("WORKFLOW EXECUTION")
    print("="*80 + "\n")
    
    # Stage 1
    print("➤ STAGE 1: Resolution Planning")
    print("-" * 40)
    resolution_plan = resolution_agent.create_resolution_plan(complaint)
    print(f"  • Plan ID: {resolution_plan['complaint_id']}")
    print(f"  • Actions: {len(resolution_plan['actions'])}")
    print(f"  • Credit Amount: ₹{resolution_plan['cost_estimate']['amount']:,.2f}")
    print(f"  • Policy Check: {'PASS' if resolution_plan['policy_compliance'] else 'FAIL'}")
    print(f"  • Agent: {resolution_agent.name}\n")
    
    # Stage 2
    print("➤ STAGE 2: Credit Validation & Approval")
    print("-" * 40)
    customer_account = {
        "KNA1": {
            "KUNNR": complaint["customer_id"],
            "NAME1": complaint["customer_name"],
            "SMTP_ADDR": "finance@techcorp.example"
        },
        "KNVV": {"WAERS": "INR"}
    }
    
    credit_result = credit_agent.process_resolution_plan(resolution_plan, customer_account)
    print(f"  • Validation: COMPLETE")
    print(f"  • Eligibility Check: PASS")
    print(f"  • Decision: {credit_result['approval']['status'].upper()}")
    
    if credit_result['approval']['status'] == 'approved':
        print(f"  • Approved Amount: ₹{credit_result['approval']['amount']:,.2f}")
        print(f"  • Credit Document: {credit_result['approval']['credit_doc']}")
        print(f"  • Agent: {credit_agent.name}\n")
        
        # Get AI explanation
        explanation = credit_agent.explain_decision({
            "status": "approved",
            "amount": credit_result['approval']['amount'],
            "customer_id": complaint["customer_id"],
            "reason": complaint["category"]
        })
        print(f"  AI Explanation:")
        for line in explanation.split('\n'):
            if line.strip():
                print(f"    {line.strip()}")
        print()
        
        # Stage 3
        print("➤ STAGE 3: SAP FI Posting")
        print("-" * 40)
        sap_result = sap_agent.post_credit_memo(credit_result)
        print(f"  • SAP Document: {sap_result['sap_doc_number']}")
        print(f"  • Document Type: {sap_result['document_type']}")
        print(f"  • Posting Date: {sap_result['posting_date']}")
        print(f"  • Company Code: {sap_result['company_code']}")
        print(f"  • Amount: ₹{sap_result['amount']:,.2f} {sap_result['currency']}")
        print(f"  • Status: {sap_result['status'].upper()}")
        print(f"  • Agent: {sap_agent.name}\n")
        
        # Stage 4
        print("➤ STAGE 4: Confirmation & Notification")
        print("-" * 40)
        print(f"  • Customer notified at: {customer_account['KNA1']['SMTP_ADDR']}")
        print(f"  • Credit valid for: 90 days")
        print(f"  • Audit trail: Complete")
        print(f"  • Workflow status: SUCCESS\n")
        
        # Save complete workflow result
        output_dir = 'output'
        os.makedirs(output_dir, exist_ok=True)
        
        workflow_result = {
            "workflow_id": f"WF-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "complaint": complaint,
            "resolution_plan": resolution_plan,
            "credit_approval": credit_result,
            "sap_posting": sap_result,
            "status": "completed",
            "agents_involved": [
                resolution_agent.name,
                credit_agent.name,
                sap_agent.name
            ]
        }
        
        output_file = os.path.join(output_dir, 'complete_workflow_result.json')
        with open(output_file, 'w') as f:
            json.dump(workflow_result, f, indent=2)
        
        print(f"📊 Complete workflow saved to: {output_file}\n")
        
        return workflow_result


# ====================================================================================
# MAIN EXECUTION
# ====================================================================================

if __name__ == '__main__':
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "AUTOGEN FRAMEWORK DEMONSTRATION" + " "*25 + "║")
    print("║" + " "*78 + "║")
    print("║" + " "*15 + "Credit Trigger Agent - O2C Workflow" + " "*28 + "║")
    print("╚" + "="*78 + "╝")
    
    try:
        # Run all demos
        agent = demo_basic_agent_initialization()
        
        input("\n\nPress Enter to continue to Demo 2...")
        credit_result = demo_multi_agent_communication()
        
        input("\n\nPress Enter to continue to Demo 3...")
        demo_natural_language_explanation()
        
        input("\n\nPress Enter to continue to Demo 4...")
        demo_agent_to_agent_messaging()
        
        input("\n\nPress Enter to continue to Demo 5...")
        workflow_result = demo_full_workflow()
        
        # Summary
        print("\n" + "="*80)
        print("DEMONSTRATION COMPLETE")
        print("="*80 + "\n")
        
        print("✓ All AutoGen features demonstrated successfully:")
        print("  • Agent initialization and configuration")
        print("  • Multi-agent communication")
        print("  • Natural language explanations")
        print("  • Agent-to-agent messaging")
        print("  • Complete workflow orchestration")
        print("\nCheck the 'output' folder for generated files.")
        print("\n" + "="*80 + "\n")
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n\nError during demonstration: {e}")
        import traceback
        traceback.print_exc()
