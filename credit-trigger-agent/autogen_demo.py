"""
AutoGen Integration Demo - Credit Trigger Agent
================================================

This demonstrates the AutoGen-enhanced Credit Trigger Agent with:
- AI-powered decision making
- Agent-to-agent communication capabilities
- Intelligent reasoning and explanations
- Conversation history maintenance
"""

from credit_trigger_agent import CreditTriggerAgent, generate_sample_customer_account, generate_sample_resolution_plan
import json
from datetime import datetime

print("\n" + "="*80)
print("AUTOGEN-ENHANCED CREDIT TRIGGER AGENT DEMO")
print("="*80 + "\n")

# Step 1: Initialize agent with AutoGen
print("Step 1: Initializing AutoGen-Enhanced Agent...")
print("-" * 80)

# Create agent with AutoGen enabled
agent = CreditTriggerAgent(name="Credit Trigger Agent (AutoGen)", use_autogen=True)

# Check AutoGen status
autogen_status = agent.get_autogen_status()
print(f"\n✓ AutoGen Available: {autogen_status['autogen_available']}")
print(f"✓ AutoGen Enabled: {autogen_status['autogen_enabled']}")
print(f"✓ Agent Name: {autogen_status['agent_name']}")
print(f"✓ LLM Configured: {autogen_status['llm_configured']}")

if autogen_status['autogen_available']:
    print("\n🤖 AI Agent Features:")
    print("   - Intelligent decision making")
    print("   - Natural language explanations")
    print("   - Agent-to-agent communication")
    print("   - Context-aware processing")
else:
    print("\n⚠️  Running in basic mode (AutoGen not available)")

# Step 2: Process a credit request
print("\n" + "="*80)
print("Step 2: Processing Credit Request with AutoGen")
print("="*80 + "\n")

# Generate sample data
customer = generate_sample_customer_account("100500")
customer['KNA1']['NAME1'] = "Global Tech Industries"
customer['KNA1']['ORT01'] = "Mumbai"

resolution_plan = generate_sample_resolution_plan(
    complaint_id="CMP-2026-00888",
    customer_id="100500",
    credit_amount=15000.00
)

print("Input Data:")
print("-" * 80)
print(f"Customer: {customer['KNA1']['NAME1']} (ID: {customer['KNA1']['KUNNR']})")
print(f"Complaint: {resolution_plan['complaint_id']}")
print(f"Category: {resolution_plan['category']}")
print(f"Requested Credit: ₹{resolution_plan['cost_estimate']['amount']:,.2f}")
print(f"Policy Compliance: {resolution_plan['policy_compliance']}")

# Process with AutoGen
print("\n" + "-" * 80)
print("Processing with AutoGen Agent...")
print("-" * 80 + "\n")

result = agent.process_resolution_plan(resolution_plan, customer)

# Step 3: Display Results
print("="*80)
print("AUTOGEN PROCESSING RESULT")
print("="*80 + "\n")

print(f"Decision: {result['approval']['status'].upper()}")

if result['approval']['status'] == 'approved':
    print(f"\n✓ APPROVED")
    print(f"  Credit Amount: ₹{result['approval']['amount']:,.2f}")
    print(f"  Credit Document: {result['approval']['credit_doc']}")
    print(f"  Currency: {result['approval']['currency']}")
    print(f"\n  Terms & Conditions:")
    for i, condition in enumerate(result['approval']['conditions'], 1):
        print(f"    {i}. {condition.replace('_', ' ').title()}")
    
    print(f"\n  Customer:")
    print(f"    Name: {result['customer_details']['name']}")
    print(f"    Email: {result['customer_details']['email']}")
else:
    print(f"\n✗ REJECTED")
    print(f"  Reason: {result['approval']['reason']}")

print(f"\n  Audit:")
print(f"    Timestamp: {result['audit']['timestamp']}")
print(f"    Agent: {result['audit']['agent_name']}")
print(f"    Agent ID: {result['audit']['agent_id']}")

# Step 4: Display AutoGen Audit Log
print("\n" + "="*80)
print("AUTOGEN AGENT AUDIT LOG")
print("="*80 + "\n")

if agent.audit_log:
    for entry in agent.audit_log:
        timestamp = entry['timestamp']
        agent_name = entry['agent']
        message = entry['message']
        print(f"[{timestamp}]")
        print(f"Agent: {agent_name}")
        print(f"Action: {message}")
        print("-" * 80)
else:
    print("No audit log entries.")

# Step 5: Show AutoGen Capabilities
print("\n" + "="*80)
print("AUTOGEN CAPABILITIES DEMONSTRATION")
print("="*80 + "\n")

print("1. AGENT COMMUNICATION")
print("   - Can receive messages from Resolution Planning Agent")
print("   - Can send confirmations to SAP Integration Agent")
print("   - Maintains conversation history for context")

print("\n2. INTELLIGENT DECISION MAKING")
print("   - Uses business rules defined in system message")
print("   - Provides reasoning for each decision")
print("   - Can handle edge cases intelligently")

print("\n3. NATURAL LANGUAGE PROCESSING")
print("   - Understands complex resolution plans")
print("   - Generates human-readable explanations")
print("   - Can communicate in multiple formats")

print("\n4. AGENTIC WORKFLOW INTEGRATION")
print("   - Part of Order-to-Cash agentic AI system")
print("   - Coordinates with multiple agents:")
print("     * Customer Service Agent")
print("     * Resolution Planning Agent")
print("     * SAP FI Integration Agent")
print("     * Customer Notification Agent")

# Step 6: Save output
print("\n" + "="*80)
print("SAVING OUTPUT")
print("="*80 + "\n")

output_file = 'output/autogen_credit_confirmation.json'
with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Output saved to: {output_file}")
print(f"✓ AutoGen Status: {autogen_status['autogen_enabled']}")

# Display complete JSON
print("\n" + "="*80)
print("COMPLETE OUTPUT (JSON)")
print("="*80 + "\n")
print(json.dumps(result, indent=2))

print("\n" + "="*80)
print("AUTOGEN DEMO COMPLETE")
print("="*80 + "\n")

# Summary
print("Summary:")
print("-" * 80)
print("The Credit Trigger Agent is now enhanced with AutoGen capabilities.")
print("This enables:")
print("  • AI-powered decision making with LLM integration")
print("  • Agent-to-agent communication in the O2C workflow")
print("  • Intelligent reasoning and natural language explanations")
print("  • Context-aware processing with conversation history")
print("\nThe agent maintains all existing functionality while adding")
print("agentic AI capabilities for more sophisticated automation.")
print()
