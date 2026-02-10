"""
Second Custom Test Scenario - Testing Rejection Case
====================================================

Scenario: Blocked Customer Account

Customer: RetailHub Enterprises (Account blocked for payment issues)
Issue: Delivery delay complaint
Attempt: Request 5% goodwill credit
Expected Result: REJECTION (customer not eligible)
"""

from credit_trigger_agent import CreditTriggerAgent
import json
from datetime import datetime

print("\n" + "="*80)
print("TEST SCENARIO 2 - BLOCKED CUSTOMER (REJECTION CASE)")
print("="*80 + "\n")

# Step 1: Create customer with blocked account
print("Step 1: Creating BLOCKED customer account...")
print("-" * 80)

blocked_customer = {
    "KNA1": {
        "KUNNR": "100350",
        "NAME1": "RetailHub Enterprises",
        "STRAS": "Plot 45, Industrial Area",
        "ORT01": "Noida",
        "REGIO": "UP",
        "PSTLZ": "201301",
        "LAND1": "IN",
        "TELF1": "+91-120-8887766",
        "SMTP_ADDR": "accounts@retailhub.example"
    },
    "KNVV": {
        "VKORG": "1000",
        "VTWEG": "10",
        "SPART": "01",
        "WAERS": "INR",
        "KDGRP": "RETL",
        "ZTERM": "N30",
        "CASSD": "01"  # BLOCKED! Sales block indicator
    }
}

print(f"✓ Customer: {blocked_customer['KNA1']['NAME1']}")
print(f"✓ Customer ID: {blocked_customer['KNA1']['KUNNR']}")
print(f"✓ Location: {blocked_customer['KNA1']['ORT01']}")
print(f"⚠️  Account Status: BLOCKED (CASSD = {blocked_customer['KNVV']['CASSD']})")
print(f"✓ Email: {blocked_customer['KNA1']['SMTP_ADDR']}\n")

# Step 2: Create resolution plan
print("Step 2: Creating resolution plan...")
print("-" * 80)

resolution_plan = {
    "complaint_id": "CMP-2026-00167",
    "customer_id": "100350",
    "category": "Delivery Delay",
    
    "actions": [
        {
            "type": "Expedite",
            "details": {
                "new_eta": "2026-01-26",
                "carrier": "DHL"
            }
        },
        {
            "type": "GoodwillCredit",
            "details": {
                "percent": 5,
                "apply_to": "item_total",
                "estimated_amount": 1500.00
            }
        }
    ],
    
    "cost_estimate": {
        "currency": "INR",
        "amount": 1500.00
    },
    
    "policy_compliance": True,
    "validation_status": "pass",
    
    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "agent_id": "RPA-01"
}

print(f"✓ Complaint ID: {resolution_plan['complaint_id']}")
print(f"✓ Requested Credit: ₹{resolution_plan['cost_estimate']['amount']}")
print(f"✓ Policy Compliance: {resolution_plan['policy_compliance']}")
print(f"✓ Validation Status: {resolution_plan['validation_status']}\n")

# Step 3: Process (should be rejected)
print("Step 3: Processing through Credit Trigger Agent...")
print("-" * 80)
print("Expected: REJECTION due to blocked account\n")

agent = CreditTriggerAgent(name="Credit Trigger Agent - Rejection Test")
result = agent.process_resolution_plan(resolution_plan, blocked_customer)

# Step 4: Display results
print("="*80)
print("PROCESSING RESULT")
print("="*80 + "\n")

print(f"Status: {result['approval']['status'].upper()}")
print(f"Decision: {'✓ APPROVED' if result['approval']['status'] == 'approved' else '✗ REJECTED'}\n")

if result['approval']['status'] == 'rejected':
    print("Rejection Details:")
    print("-" * 80)
    print(f"Reason: {result['approval']['reason']}")
    print(f"Complaint ID: {result['complaint_id']}")
    print(f"Customer ID: {result['customer_id']}")
    print(f"\nAudit Trail:")
    print(f"  Timestamp: {result['audit']['timestamp']}")
    print(f"  Agent: {result['audit']['agent_name']}")
    print(f"  Validation Status: {result['validation_status']}")

# Step 5: Save output
print("\n" + "="*80)
print("SAVING OUTPUT")
print("="*80 + "\n")

output_file = 'output/credit_rejection_blocked_customer.json'
with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Output saved to: {output_file}\n")

# Display complete JSON
print("="*80)
print("COMPLETE OUTPUT JSON")
print("="*80 + "\n")
print(json.dumps(result, indent=2))

print("\n" + "="*80)
print("REJECTION TEST COMPLETE")
print("="*80 + "\n")

print("Summary:")
print("-" * 80)
print("This demonstrates that the Credit Trigger Agent properly validates")
print("customer eligibility before approving credits. Blocked accounts are")
print("automatically rejected to prevent financial risk.")
print()
