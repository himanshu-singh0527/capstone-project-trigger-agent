"""
Custom Test Scenario for Credit Trigger Agent
==============================================

Scenario: Quality Issue - Damaged Product Received

Customer: TechMart Solutions (Premium customer)
Issue: Received damaged laptop, customer very upset
Resolution: Replace product + 10% goodwill credit
Order Value: ₹85,000
Credit Amount: ₹8,500 (10% goodwill)
"""

from credit_trigger_agent import CreditTriggerAgent, generate_sample_customer_account, generate_sample_resolution_plan
import json
from datetime import datetime

print("\n" + "="*80)
print("CUSTOM TEST SCENARIO - QUALITY ISSUE RESOLUTION")
print("="*80 + "\n")

# Step 1: Create custom customer account (Premium customer)
print("Step 1: Creating customer account for TechMart Solutions...")
print("-" * 80)

custom_customer = {
    "KNA1": {
        "KUNNR": "100245",                          # Customer ID
        "NAME1": "TechMart Solutions Pvt Ltd",      # Company name
        "STRAS": "Tower B, Cyber City",             # Address
        "ORT01": "Gurgaon",                         # City
        "REGIO": "HR",                              # State: Haryana
        "PSTLZ": "122002",                          # Postal code
        "LAND1": "IN",                              # Country: India
        "TELF1": "+91-124-4567890",                 # Phone
        "SMTP_ADDR": "purchase@techmart.example"    # Email
    },
    "KNVV": {
        "VKORG": "1000",        # Sales organization
        "VTWEG": "10",          # Distribution channel
        "SPART": "02",          # Division: IT Products
        "WAERS": "INR",         # Currency: Indian Rupees
        "KDGRP": "CORP",        # Customer group: Corporate
        "ZTERM": "N45"          # Payment terms: Net 45 days (premium customer)
    }
}

print(f"✓ Customer: {custom_customer['KNA1']['NAME1']}")
print(f"✓ Customer ID: {custom_customer['KNA1']['KUNNR']}")
print(f"✓ Location: {custom_customer['KNA1']['ORT01']}, {custom_customer['KNA1']['REGIO']}")
print(f"✓ Customer Type: {custom_customer['KNVV']['KDGRP']} (Corporate)")
print(f"✓ Email: {custom_customer['KNA1']['SMTP_ADDR']}\n")

# Step 2: Create custom resolution plan for quality issue
print("Step 2: Creating resolution plan for damaged product complaint...")
print("-" * 80)

custom_resolution_plan = {
    "complaint_id": "CMP-2026-00145",
    "customer_id": "100245",
    "category": "Quality Issue - Damaged Product",
    
    # Multiple actions to resolve the issue
    "actions": [
        # Action 1: Replace the damaged product
        {
            "type": "Replace",
            "details": {
                "product_id": "LAPTOP-DL-5570",
                "new_dispatch_date": "2026-01-25",
                "priority": "High",
                "carrier": "Fedex Express"
            }
        },
        
        # Action 2: Provide goodwill credit (10% for premium customer)
        {
            "type": "GoodwillCredit",
            "details": {
                "percent": 10,                  # 10% for quality issues
                "apply_to": "item_total",       # Apply to product value
                "estimated_amount": 8500.00,    # ₹85,000 × 10% = ₹8,500
                "reason": "Damaged product received - customer satisfaction"
            }
        }
    ],
    
    # Financial impact
    "cost_estimate": {
        "currency": "INR",
        "amount": 8500.00       # Cost of goodwill credit
    },
    
    # Compliance flags
    "policy_compliance": True,      # Approved by policy engine
    "validation_status": "pass",    # Data validated
    
    # Metadata
    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "agent_id": "RPA-01",
    "resolution_strategy": "Replace + Compensate"
}

print(f"✓ Complaint ID: {custom_resolution_plan['complaint_id']}")
print(f"✓ Issue Type: {custom_resolution_plan['category']}")
print(f"✓ Resolution Strategy: {custom_resolution_plan['resolution_strategy']}")
print(f"✓ Actions:")
print(f"  - Replace damaged product (Fedex Express)")
print(f"  - Goodwill credit: 10% = ₹{custom_resolution_plan['cost_estimate']['amount']}")
print(f"✓ Policy Compliance: {custom_resolution_plan['policy_compliance']}")
print(f"✓ Validation Status: {custom_resolution_plan['validation_status']}\n")

# Step 3: Process through Credit Trigger Agent
print("Step 3: Processing through Credit Trigger Agent...")
print("-" * 80)

agent = CreditTriggerAgent(name="Credit Trigger Agent - Custom Test")

# Process the request
result = agent.process_resolution_plan(custom_resolution_plan, custom_customer)

# Step 4: Display results
print("\n" + "="*80)
print("PROCESSING RESULT")
print("="*80 + "\n")

print(f"Status: {result['approval']['status'].upper()}")
print(f"Decision: {'✓ APPROVED' if result['approval']['status'] == 'approved' else '✗ REJECTED'}\n")

if result['approval']['status'] == 'approved':
    print("Approval Details:")
    print("-" * 80)
    print(f"Credit Amount: ₹{result['approval']['amount']:,.2f} {result['approval']['currency']}")
    print(f"Credit Document: {result['approval']['credit_doc']}")
    print(f"\nTerms & Conditions:")
    for i, condition in enumerate(result['approval']['conditions'], 1):
        print(f"  {i}. {condition.replace('_', ' ').title()}")
    
    print(f"\nCustomer Details:")
    print(f"  Name: {result['customer_details']['name']}")
    print(f"  Email: {result['customer_details']['email']}")
    
    print(f"\nAudit Trail:")
    print(f"  Timestamp: {result['audit']['timestamp']}")
    print(f"  Agent: {result['audit']['agent_name']}")
    print(f"  Agent ID: {result['audit']['agent_id']}")
else:
    print(f"Rejection Reason: {result['approval']['reason']}")

# Step 5: Save output
print("\n" + "="*80)
print("SAVING OUTPUT")
print("="*80 + "\n")

output_file = 'output/credit_confirmation_custom_test.json'
with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Output saved to: {output_file}")
print(f"✓ Validation Status: {result['validation_status']}")

# Display the complete output JSON
print("\n" + "="*80)
print("COMPLETE OUTPUT JSON")
print("="*80 + "\n")
print(json.dumps(result, indent=2))

print("\n" + "="*80)
print("CUSTOM TEST COMPLETE")
print("="*80 + "\n")

# Show audit log
print("Agent Audit Log:")
print("-" * 80)
for entry in agent.audit_log:
    print(f"[{entry['timestamp']}] {entry['agent']}: {entry['message']}")
print()
