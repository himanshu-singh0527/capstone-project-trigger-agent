# 🚀 Credit Trigger Agent - API Documentation

## Server Status: ✅ RUNNING

**Base URL:** `http://localhost:5000`  
**AutoGen Status:** ✅ Enabled  
**Server Mode:** Development (Flask Debug Mode)

---

## 📡 Available API Endpoints

### 1. **POST /api/process-credit**
Process a credit request and generate approval/rejection.

**Request:**
```json
{
  "resolution_plan": {
    "complaint_id": "CMP-2026-00123",
    "resolution_type": "GoodwillCredit",
    "cost_estimate": {
      "amount": 5000.00,
      "currency": "INR"
    },
    "policy_compliance": true
  },
  "customer_account": {
    "KNA1": {
      "KUNNR": "100034",
      "NAME1": "Acme Retail Pvt Ltd",
      "LIFNR": "active"
    },
    "KNB1": {
      "KUNNR": "100034",
      "BUKRS": "1000"
    }
  }
}
```

**Response (Approved):**
```json
{
  "success": true,
  "result": {
    "complaint_id": "CMP-2026-00123",
    "customer_id": "100034",
    "approval": {
      "status": "approved",
      "amount": 5000.0,
      "currency": "INR",
      "credit_doc": "CR-2026-01-28-123456",
      "conditions": [
        "single_use",
        "visible_in_next_statement",
        "expires_in_90_days"
      ]
    },
    "customer_details": {
      "name": "Acme Retail Pvt Ltd",
      "email": "contact@acmeretail.example"
    },
    "audit": {
      "timestamp": "2026-01-28T12:34:56.789",
      "agent_id": "CTA-01",
      "agent_name": "Credit Trigger Agent (AutoGen)"
    },
    "validation_status": "pass"
  }
}
```

**Response (Rejected):**
```json
{
  "success": true,
  "result": {
    "complaint_id": "CMP-2026-00123",
    "customer_id": "100034",
    "approval": {
      "status": "rejected",
      "reason": "Customer account is blocked"
    },
    "validation_status": "fail"
  }
}
```

---

### 2. **GET /api/load-sample**
Load pre-existing sample input files from the `input/` directory.

**Request:**
```bash
GET http://localhost:5000/api/load-sample
```

**Response:**
```json
{
  "resolution_plan": {
    "complaint_id": "CMP-2026-00001",
    "resolution_type": "GoodwillCredit",
    "cost_estimate": {
      "amount": 2299.50,
      "currency": "INR"
    }
  },
  "customer_account": {
    "KNA1": {
      "KUNNR": "100034",
      "NAME1": "Acme Retail Pvt Ltd"
    }
  }
}
```

---

### 3. **POST /api/generate-sample**
Generate fresh sample data with custom parameters.

**Request:**
```json
{
  "customer_id": "100040",
  "complaint_id": "CMP-2026-99999",
  "credit_amount": 7500.00
}
```

**Response:**
```json
{
  "resolution_plan": {
    "complaint_id": "CMP-2026-99999",
    "customer_id": "100040",
    "resolution_type": "GoodwillCredit",
    "cost_estimate": {
      "amount": 7500.00,
      "currency": "INR"
    }
  },
  "customer_account": {
    "KNA1": {
      "KUNNR": "100040",
      "NAME1": "Sample Customer"
    }
  }
}
```

---

### 4. **GET /api/history**
Get processing history for dashboard monitoring.

**Request:**
```bash
GET http://localhost:5000/api/history
```

**Response:**
```json
{
  "history": [
    {
      "timestamp": "2026-01-28T10:15:23.456789",
      "complaint_id": "CMP-2026-00123",
      "customer_id": "100034",
      "status": "approved",
      "amount": 5000.0
    },
    {
      "timestamp": "2026-01-28T10:18:45.123456",
      "complaint_id": "CMP-2026-00124",
      "customer_id": "100999",
      "status": "rejected",
      "amount": null
    }
  ]
}
```

---

### 5. **GET /api/audit-log**
Get complete agent audit log for compliance and tracing.

**Request:**
```bash
GET http://localhost:5000/api/audit-log
```

**Response:**
```json
{
  "audit_log": [
    {
      "timestamp": "2026-01-28T10:15:23.456789",
      "agent_id": "CTA-01",
      "agent_name": "Credit Trigger Agent (AutoGen)",
      "action": "[AutoGen] Processing credit request:\n- Complaint ID: CMP-2026-00123\n- Customer: Acme Retail (ID: 100034)\n- Credit Amount: ₹5000.0\n- Policy Compliance: True\n- Validation Status: pass"
    }
  ]
}
```

---

## 🧪 Testing with cURL

### Test Process Credit (Approval)
```bash
curl -X POST http://localhost:5000/api/process-credit \
  -H "Content-Type: application/json" \
  -d '{
    "resolution_plan": {
      "complaint_id": "CMP-2026-TEST",
      "resolution_type": "GoodwillCredit",
      "cost_estimate": {"amount": 3000.00, "currency": "INR"},
      "policy_compliance": true
    },
    "customer_account": {
      "KNA1": {"KUNNR": "100034", "NAME1": "Test Customer", "LIFNR": "active"},
      "KNB1": {"KUNNR": "100034", "BUKRS": "1000"}
    }
  }'
```

### Test Load Sample
```bash
curl http://localhost:5000/api/load-sample
```

### Test Generate Sample
```bash
curl -X POST http://localhost:5000/api/generate-sample \
  -H "Content-Type: application/json" \
  -d '{"customer_id": "100050", "credit_amount": 8500.00}'
```

### Test History
```bash
curl http://localhost:5000/api/history
```

### Test Audit Log
```bash
curl http://localhost:5000/api/audit-log
```

---

## 🧪 Testing with Python

```python
import requests
import json

# Base URL
BASE_URL = "http://localhost:5000"

# 1. Load sample data
response = requests.get(f"{BASE_URL}/api/load-sample")
data = response.json()
print("✓ Sample data loaded")

# 2. Process credit request
response = requests.post(
    f"{BASE_URL}/api/process-credit",
    json=data
)
result = response.json()
print(f"✓ Credit {result['result']['approval']['status']}")

# 3. Check history
response = requests.get(f"{BASE_URL}/api/history")
history = response.json()
print(f"✓ Total requests processed: {len(history['history'])}")

# 4. Get audit log
response = requests.get(f"{BASE_URL}/api/audit-log")
audit = response.json()
print(f"✓ Audit entries: {len(audit['audit_log'])}")
```

---

## 🧪 Testing with Postman

### Collection Setup:

**1. Create New Request: Process Credit**
- Method: `POST`
- URL: `http://localhost:5000/api/process-credit`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "resolution_plan": {
    "complaint_id": "CMP-2026-00555",
    "resolution_type": "GoodwillCredit",
    "cost_estimate": {"amount": 6000, "currency": "INR"},
    "policy_compliance": true
  },
  "customer_account": {
    "KNA1": {"KUNNR": "100034", "NAME1": "Demo Customer", "LIFNR": "active"},
    "KNB1": {"KUNNR": "100034", "BUKRS": "1000"}
  }
}
```

**2. Create New Request: Load Sample**
- Method: `GET`
- URL: `http://localhost:5000/api/load-sample`

**3. Create New Request: History**
- Method: `GET`
- URL: `http://localhost:5000/api/history`

---

## 📊 Response Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200  | Success | Request processed successfully |
| 400  | Bad Request | Missing or invalid data |
| 404  | Not Found | Endpoint not found |
| 500  | Server Error | Internal processing error |

---

## 🔒 Business Rules Enforced

1. **Maximum Credit**: ₹50,000 per request
2. **Customer Status**: Account must be active (not blocked)
3. **Policy Compliance**: Resolution plan must be policy-compliant
4. **Required Fields**: 
   - Resolution plan with `complaint_id`, `cost_estimate`
   - Customer account with `KUNNR`, `NAME1`

---

## 📝 AutoGen Integration

Every API call shows AutoGen status:
- ✅ **AutoGen Available**: Framework loaded
- ✅ **AutoGen Enabled**: AI agent active
- ✅ **Agent Initialized**: "Credit Trigger Agent (AutoGen)"

All decisions are logged with AutoGen annotations in audit trail.

---

## 🌐 Access Points

- **Web UI**: http://localhost:5000 *(if index.html exists)*
- **API Base**: http://localhost:5000/api/
- **Local Network**: http://172.0.0.5:5000
- **Localhost**: http://127.0.0.1:5000

---

## 🛑 Server Control

**Start Server:**
```bash
cd C:\Users\himanshu.singh4\Desktop\capstone-project\credit-trigger-agent
python credit_trigger_agent.py
```

**Stop Server:**
- Press `Ctrl+C` in terminal

**Restart Server:**
- Server auto-restarts on code changes (Debug Mode)

---

## 📂 Output Files

All processed requests generate JSON files in `output/` directory:
```
output/
├── credit_confirmation_20260128_123456.json
├── credit_rejection_20260128_123457.json
└── autogen_credit_confirmation.json
```

---

## 🎯 Quick Test Scenario

**Step 1:** Load sample data
```bash
curl http://localhost:5000/api/load-sample
```

**Step 2:** Process the credit
```bash
curl -X POST http://localhost:5000/api/process-credit \
  -H "Content-Type: application/json" \
  -d @sample_data.json
```

**Step 3:** Check results
```bash
curl http://localhost:5000/api/history
```

---

**Server Status:** ✅ RUNNING on http://localhost:5000  
**AutoGen:** ✅ ACTIVE  
**Debugger PIN:** 903-054-853

**Ready to process credit requests! 🚀**
