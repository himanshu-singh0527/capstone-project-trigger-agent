# Credit Trigger Agent Project

This project implements the Credit Trigger Agent using the autogen framework with a Flask-based web interface. The agent automates the process of initiating goodwill credits or refunds based on resolution plans, ensuring compliance with credit policies and generating confirmation receipts.

## Features

- 🌐 **Web-based User Interface**: Modern, responsive frontend
- 📊 **Real-time Processing**: Instant credit request processing
- 📜 **History Tracking**: View all previous credit confirmations
- 🔄 **Sample Data**: Load pre-configured test data
- 📱 **Responsive Design**: Works on desktop and mobile
- 🔒 **Input Validation**: JSON validation and error handling
- 🎨 **Professional UI**: Clean, intuitive interface

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install Flask flask-cors
```

## Running the Application

### Web Application Mode (Default)

Start the Flask server:
```bash
python credit_trigger_agent.py
```

Then open your browser to: **http://localhost:5000**

### CLI Mode

For command-line usage:
```bash
python credit_trigger_agent.py cli
```

## Using the Web Interface

1. **Load Sample Data**: Click the "Load Sample Data" button to populate the form with example data
2. **Enter Data**: Input customer account and resolution plan in JSON format
3. **Process Credit**: Click "Process Credit Request" to submit the request
4. **View Results**: See the confirmation details displayed below the form
5. **Check History**: Scroll down to see all previous processing records

## API Endpoints

### Web Interface
- `GET /` - Main web interface

### API Endpoints
- `POST /api/process-credit` - Process a credit request
  - Body: `{"customer_account": {...}, "resolution_plan": {...}}`
  - Returns: Credit confirmation details

- `GET /api/load-sample` - Load sample data files
  - Returns: Sample customer account and resolution plan

- `GET /api/history` - Get all processing history
  - Returns: Array of all credit confirmations

## Project Structure

```
credit-trigger-agent/
├── credit_trigger_agent.py    # Main agent with Flask API
├── templates/
│   └── index.html              # Web interface template
├── static/
│   ├── style.css               # UI styling
│   └── script.js               # Frontend JavaScript
├── data_sources/
│   └── sap_fi_bkpf_bseg.json  # Credit policy rules
├── input/
│   ├── customer_profile_sample_01.json    # Sample customer data
│   └── resolution_plan_output_01.json     # Sample resolution plan
├── output/                     # Generated credit confirmations
│   └── credit_confirmation_*.json
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Sample Request Format

### Customer Account JSON:
```json
{
  "KNA1": {
    "KUNNR": "100034",
    "NAME1": "Acme Retail Pvt Ltd",
    "STRAS": "12 MG Road",
    "ORT01": "Bengaluru"
  },
  "KNVV": {
    "VKORG": "1000",
    "WAERS": "INR"
  }
}
```

### Resolution Plan JSON:
```json
{
  "complaint_id": "CMP-2025-00089",
  "customer_id": "100034",
  "category": "Delivery Delay",
  "actions": [
    {
      "type": "GoodwillCredit",
      "details": {
        "percent": 5,
        "estimated_amount": 2299.5
      }
    }
  ],
  "cost_estimate": {
    "currency": "INR",
    "amount": 2299.5
  }
}
```

## Files

### data_sources/sap_fi_bkpf_bseg.json
Contains sample data for credit policy rules.

### input/customer_profile_sample_01.json
Sample customer profile data.

### input/resolution_plan_output_01.json
Sample resolution plan data.

### output/credit_confirmation_output_01.json
Generated credit confirmation output.

### credit_trigger_agent.py
The implementation of the Credit Trigger Agent.

### README.md
Project documentation.