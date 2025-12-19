// Dashboard JavaScript - Real-time Updates and Data Visualization

let industryChart = null;
let allOpportunities = [];
let autoRefreshInterval = null;

// Initialize dashboard on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard initializing...');
    loadAllData();
    setupEventListeners();
    startAutoRefresh();
});

// Setup event listeners
function setupEventListeners() {
    document.getElementById('checkNowBtn').addEventListener('click', checkNow);
    document.getElementById('refreshBtn').addEventListener('click', loadAllData);
    document.getElementById('searchInput').addEventListener('input', filterOpportunities);
}

// Load all dashboard data
async function loadAllData() {
    showNotification('Loading data...', 'info');

    try {
        await Promise.all([
            loadStats(),
            loadOpportunities(),
            loadHistory()
        ]);
        showNotification('Dashboard updated successfully', 'success');
    } catch (error) {
        console.error('Error loading data:', error);
        showNotification('Error loading data: ' + error.message, 'error');
    }
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        if (data.success) {
            const stats = data.stats;
            document.getElementById('totalOpportunities').textContent = stats.total_opportunities || 0;
            document.getElementById('totalIndustries').textContent = stats.industries || 0;
            document.getElementById('recentNew').textContent = stats.recent_new || 0;
            document.getElementById('lastUpdated').textContent = formatDate(stats.last_updated) || 'Never';

            // Update industry chart
            updateIndustryChart(stats.industry_breakdown);
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load opportunities
async function loadOpportunities() {
    try {
        const response = await fetch('/api/opportunities');
        const data = await response.json();

        if (data.success) {
            allOpportunities = data.opportunities || [];
            displayOpportunities(allOpportunities);
        }
    } catch (error) {
        console.error('Error loading opportunities:', error);
    }
}

// Display opportunities in table
function displayOpportunities(opportunities) {
    const tbody = document.getElementById('opportunitiesBody');

    if (opportunities.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="loading">No opportunities found</td></tr>';
        return;
    }

    tbody.innerHTML = opportunities.map((opp, index) => `
        <tr>
            <td>${index + 1}</td>
            <td><strong>${escapeHtml(opp.procurement_industry)}</strong></td>
            <td>${escapeHtml(opp.description)}</td>
            <td>${formatDate(opp.scraped_date)}</td>
        </tr>
    `).join('');
}

// Filter opportunities by search
function filterOpportunities(event) {
    const searchTerm = event.target.value.toLowerCase();

    if (!searchTerm) {
        displayOpportunities(allOpportunities);
        return;
    }

    const filtered = allOpportunities.filter(opp =>
        opp.procurement_industry.toLowerCase().includes(searchTerm) ||
        opp.description.toLowerCase().includes(searchTerm)
    );

    displayOpportunities(filtered);
}

// Load change history
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();

        if (data.success) {
            displayHistory(data.history || []);
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Display change history
function displayHistory(history) {
    const container = document.getElementById('recentChanges');

    if (history.length === 0) {
        container.innerHTML = '<div class="loading">No changes detected yet</div>';
        return;
    }

    // Show last 10 changes
    const recentHistory = history.slice(-10).reverse();

    container.innerHTML = recentHistory.map(change => {
        const hasNew = change.new_count > 0;
        const hasRemoved = change.removed_count > 0;
        const changeClass = hasNew ? 'new' : (hasRemoved ? 'removed' : '');

        let summary = '';
        if (hasNew) summary += `${change.new_count} new`;
        if (hasNew && hasRemoved) summary += ', ';
        if (hasRemoved) summary += `${change.removed_count} removed`;

        return `
            <div class="change-item ${changeClass}">
                <div class="change-timestamp">${formatDateTime(change.timestamp)}</div>
                <div class="change-details">${summary || 'No changes'}</div>
                ${change.total_current ? `<div class="change-summary">Total: ${change.total_current} opportunities</div>` : ''}
            </div>
        `;
    }).join('');
}

// Update industry breakdown chart
function updateIndustryChart(industryData) {
    const ctx = document.getElementById('industryChart');

    if (!industryData || Object.keys(industryData).length === 0) {
        ctx.parentElement.innerHTML = '<p class="loading">No industry data available</p>';
        return;
    }

    // Destroy existing chart if it exists
    if (industryChart) {
        industryChart.destroy();
    }

    // Prepare data
    const industries = Object.keys(industryData);
    const counts = Object.values(industryData);

    // Create chart
    industryChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: industries,
            datasets: [{
                data: counts,
                backgroundColor: [
                    '#0066cc',
                    '#28a745',
                    '#dc3545',
                    '#ffc107',
                    '#17a2b8',
                    '#6610f2',
                    '#e83e8c',
                    '#fd7e14'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Check for new opportunities now
async function checkNow() {
    const btn = document.getElementById('checkNowBtn');
    btn.disabled = true;
    btn.textContent = 'Checking...';

    showNotification('Checking for new opportunities...', 'info');

    try {
        const response = await fetch('/api/check-now');
        const data = await response.json();

        if (data.success) {
            const changes = data.changes;

            if (changes.new_count > 0) {
                showNotification(`${changes.new_count} NEW opportunities found!`, 'success');
                highlightNewOpportunities();
            } else if (changes.removed_count > 0) {
                showNotification(`${changes.removed_count} opportunities removed`, 'info');
            } else {
                showNotification('No new changes detected', 'info');
            }

            // Reload all data
            await loadAllData();
        } else {
            showNotification('Error checking for opportunities', 'error');
        }
    } catch (error) {
        console.error('Error checking now:', error);
        showNotification('Error: ' + error.message, 'error');
    } finally {
        btn.disabled = false;
        btn.textContent = 'Check Now';
    }
}

// Highlight new opportunities in table
function highlightNewOpportunities() {
    const rows = document.querySelectorAll('#opportunitiesTable tbody tr');
    rows.forEach((row, index) => {
        if (index < 5) { // Highlight first 5 rows
            row.classList.add('highlight');
        }
    });
}

// Auto-refresh every 5 minutes
function startAutoRefresh() {
    // Clear existing interval if any
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
    }

    // Refresh every 5 minutes (300000 ms)
    autoRefreshInterval = setInterval(() => {
        console.log('Auto-refreshing dashboard...');
        loadAllData();
    }, 300000);
}

// Show notification
function showNotification(message, type = 'info') {
    const container = document.getElementById('notifications');

    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;

    container.appendChild(notification);

    // Remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

// Utility: Format date
function formatDate(dateString) {
    if (!dateString || dateString === 'Never') return dateString;

    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    } catch (error) {
        return dateString;
    }
}

// Utility: Format date and time
function formatDateTime(dateString) {
    if (!dateString) return '';

    try {
        const date = new Date(dateString);
        return date.toLocaleString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch (error) {
        return dateString;
    }
}

// Utility: Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Add slide out animation to CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
