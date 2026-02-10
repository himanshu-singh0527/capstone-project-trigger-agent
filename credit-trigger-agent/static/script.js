// API Base URL
const API_BASE = '';

// DOM Elements
const creditForm = document.getElementById('creditForm');
const loadSampleBtn = document.getElementById('loadSampleBtn');
const clearBtn = document.getElementById('clearBtn');
const customerAccountInput = document.getElementById('customerAccount');
const resolutionPlanInput = document.getElementById('resolutionPlan');
const resultSection = document.getElementById('resultSection');
const resultContent = document.getElementById('resultContent');
const historyContent = document.getElementById('historyContent');
const refreshHistoryBtn = document.getElementById('refreshHistoryBtn');
const loadingOverlay = document.getElementById('loadingOverlay');
const submitBtn = document.getElementById('submitBtn');

// Tab Switching Functionality
document.addEventListener('DOMContentLoaded', () => {
    // Handle tab switching
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.getAttribute('data-tab');
            
            // Remove active class from all buttons and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked button and target content
            button.classList.add('active');
            document.getElementById(targetTab).classList.add('active');
        });
    });
    
    // Load history on page load
    loadHistory();
});

// Show/Hide Loading Overlay
function showLoading() {
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

// Load Sample Data
loadSampleBtn.addEventListener('click', async () => {
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/api/load-sample`);
        const data = await response.json();
        
        if (response.ok) {
            customerAccountInput.value = JSON.stringify(data.customer_account, null, 2);
            resolutionPlanInput.value = JSON.stringify(data.resolution_plan, null, 2);
            showMessage('Sample data loaded successfully!', 'success');
        } else {
            showMessage(data.error || 'Failed to load sample data', 'error');
        }
    } catch (error) {
        showMessage('Error loading sample data: ' + error.message, 'error');
    } finally {
        hideLoading();
    }
});

// Clear Form
clearBtn.addEventListener('click', () => {
    customerAccountInput.value = '';
    resolutionPlanInput.value = '';
    resultSection.style.display = 'none';
});

// Submit Form
creditForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    try {
        showLoading();
        submitBtn.disabled = true;
        
        // Parse JSON inputs
        let customerAccount, resolutionPlan;
        try {
            customerAccount = JSON.parse(customerAccountInput.value);
            resolutionPlan = JSON.parse(resolutionPlanInput.value);
        } catch (error) {
            throw new Error('Invalid JSON format. Please check your input.');
        }
        
        // Send request
        const response = await fetch(`${API_BASE}/api/process-credit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                customer_account: customerAccount,
                resolution_plan: resolutionPlan
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResult(data.confirmation);
            showMessage('Credit request processed successfully!', 'success');
            loadHistory(); // Refresh history
        } else {
            showMessage(data.error || 'Failed to process credit request', 'error');
        }
    } catch (error) {
        showMessage('Error: ' + error.message, 'error');
    } finally {
        hideLoading();
        submitBtn.disabled = false;
    }
});

// Display Result
function displayResult(confirmation) {
    resultSection.style.display = 'block';
    
    const status = confirmation.status || 'unknown';
    const statusClass = status === 'approved' ? 'status-approved' : 
                       status === 'rejected' ? 'status-rejected' : 
                       'status-pending';
    
    let html = `
        <div class="result-item">
            <strong>Status:</strong>
            <span class="status-badge ${statusClass}">${status}</span>
        </div>
    `;
    
    if (confirmation.amount !== undefined) {
        html += `
            <div class="result-item">
                <strong>Amount:</strong> 
                ${confirmation.amount} ${confirmation.currency || 'INR'}
            </div>
        `;
    }
    
    if (confirmation.credit_doc) {
        html += `
            <div class="result-item">
                <strong>Credit Document:</strong> ${confirmation.credit_doc}
            </div>
        `;
    }
    
    if (confirmation.reason) {
        html += `
            <div class="result-item">
                <strong>Reason:</strong> ${confirmation.reason}
            </div>
        `;
    }
    
    if (confirmation.receipt) {
        html += `
            <div class="result-item">
                <strong>Receipt:</strong> ${confirmation.receipt}
            </div>
        `;
    }
    
    if (confirmation.timestamp) {
        html += `
            <div class="result-item">
                <strong>Timestamp:</strong> ${new Date(confirmation.timestamp).toLocaleString()}
            </div>
        `;
    }
    
    // Show full JSON
    html += `
        <div class="result-item">
            <strong>Full Response:</strong>
            <div class="json-viewer">${formatJSON(confirmation)}</div>
        </div>
    `;
    
    resultContent.innerHTML = html;
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Format JSON for display
function formatJSON(obj) {
    return JSON.stringify(obj, null, 2)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"([^"]+)":/g, '<span class="json-key">"$1"</span>:')
        .replace(/: "([^"]*)"/g, ': <span class="json-string">"$1"</span>')
        .replace(/: (\d+)/g, ': <span class="json-number">$1</span>');
}

// Load History
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/api/history`);
        const data = await response.json();
        
        if (response.ok) {
            displayHistory(data.history);
        } else {
            historyContent.innerHTML = `<p class="error-message">${data.error}</p>`;
        }
    } catch (error) {
        historyContent.innerHTML = `<p class="error-message">Error loading history: ${error.message}</p>`;
    }
}

// Display History
function displayHistory(history) {
    if (!history || history.length === 0) {
        historyContent.innerHTML = '<p class="loading">No history available yet.</p>';
        return;
    }
    
    let html = '';
    history.forEach((item, index) => {
        const status = item.approval?.status || item.status || 'unknown';
        const statusClass = status === 'approved' ? 'status-approved' : 
                           status === 'rejected' ? 'status-rejected' : 
                           'status-pending';
        
        const complaintId = item.complaint_id || 'N/A';
        const customerId = item.customer_id || 'N/A';
        const amount = item.approval?.amount || item.amount || 'N/A';
        const currency = item.approval?.currency || item.currency || 'INR';
        const timestamp = item.audit?.timestamp || item.timestamp || 'N/A';
        const creditDoc = item.approval?.credit_doc || item.credit_doc || 'N/A';
        
        html += `
            <div class="history-item">
                <div class="history-header">
                    <div class="history-id">Request #${index + 1} - ${complaintId}</div>
                    <span class="status-badge ${statusClass}">${status}</span>
                </div>
                <div class="history-details">
                    <div class="history-detail">
                        <strong>Customer ID:</strong> ${customerId}
                    </div>
                    <div class="history-detail">
                        <strong>Amount:</strong> ${amount} ${currency}
                    </div>
                    <div class="history-detail">
                        <strong>Credit Doc:</strong> ${creditDoc}
                    </div>
                    <div class="history-detail">
                        <strong>Time:</strong> ${formatTimestamp(timestamp)}
                    </div>
                </div>
            </div>
        `;
    });
    
    historyContent.innerHTML = html;
}

// Format Timestamp
function formatTimestamp(timestamp) {
    if (timestamp === 'N/A') return 'N/A';
    try {
        return new Date(timestamp).toLocaleString();
    } catch {
        return timestamp;
    }
}

// Show Message
function showMessage(message, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = type === 'success' ? 'success-message' : 'error-message';
    messageDiv.textContent = message;
    
    // Insert after the form
    creditForm.parentNode.insertBefore(messageDiv, creditForm.nextSibling);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        messageDiv.remove();
    }, 5000);
}


// Refresh History Button
refreshHistoryBtn.addEventListener('click', loadHistory);

// Auto-format JSON on blur
customerAccountInput.addEventListener('blur', function() {
    try {
        const obj = JSON.parse(this.value);
        this.value = JSON.stringify(obj, null, 2);
    } catch (e) {
        // Invalid JSON, don't format
    }
});

resolutionPlanInput.addEventListener('blur', function() {
    try {
        const obj = JSON.parse(this.value);
        this.value = JSON.stringify(obj, null, 2);
    } catch (e) {
        // Invalid JSON, don't format
    }
});
