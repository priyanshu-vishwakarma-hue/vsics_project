class FinanceManager {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.events = [];
        this.editingTransactionId = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadEvents();
        this.loadFinanceStats();
        this.loadFinances();
    }

    bindEvents() {
        // Filter and create buttons
        document.getElementById('filterBtn').addEventListener('click', () => this.handleFilterChange());
        document.getElementById('createTransactionBtn').addEventListener('click', () => this.showCreateTransactionModal());
        
        // Save transaction button
        document.getElementById('saveTransactionBtn').addEventListener('click', () => this.handleSaveTransaction());

        // Form validation
        document.getElementById('transactionForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSaveTransaction();
        });

        // Set default date to today
        document.getElementById('transactionDate').value = new Date().toISOString().split('T')[0];
    }

    async loadEvents() {
        try {
            const response = await apiClient.getEvents({ format: 'json', per_page: 100 });
            this.events = response.events || [];
            this.renderEventOptions();
        } catch (error) {
            console.error('Error loading events:', error);
        }
    }

    renderEventOptions() {
        const eventFilter = document.getElementById('eventFilter');
        const transactionEvent = document.getElementById('transactionEvent');
        
        const currentFilterValue = eventFilter.value;
        const currentTransactionValue = transactionEvent.value;
        
        // Update filter dropdown
        eventFilter.innerHTML = '<option value="">All Events</option>';
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            eventFilter.appendChild(option);
        });
        eventFilter.value = currentFilterValue;
        
        // Update transaction modal dropdown
        transactionEvent.innerHTML = '<option value="">Select Event</option>';
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            transactionEvent.appendChild(option);
        });
        transactionEvent.value = currentTransactionValue;
    }

    async loadFinanceStats() {
        try {
            const stats = await apiClient.getFinanceStats();
            this.renderStats(stats);
        } catch (error) {
            console.error('Error loading finance stats:', error);
            // Set default values if stats fail to load
            this.renderStats({
                total_revenue: 0,
                total_expenses: 0,
                net_profit: 0,
                pending_count: 0
            });
        }
    }

    renderStats(stats) {
        document.getElementById('totalRevenue').textContent = this.formatCurrency(stats.total_revenue || 0);
        document.getElementById('totalExpenses').textContent = this.formatCurrency(stats.total_expenses || 0);
        document.getElementById('netProfit').textContent = this.formatCurrency(stats.net_profit || 0);
        
        // Update change indicators (simplified for now)
        document.getElementById('revenueChange').textContent = 'Current period';
        document.getElementById('expenseChange').textContent = 'Current period';
        document.getElementById('profitChange').textContent = 'Current period';
    }

    async loadFinances(page = 1) {
        try {
            this.showLoading();
            
            const filters = {
                page: page,
                per_page: 10,
                format: 'json',
                ...this.currentFilters
            };

            console.log('Loading finances with filters:', filters);
            const response = await apiClient.getFinances(filters);
            console.log('Finances response:', response);

            this.renderFinances(response.finances || []);
            this.renderPagination(response.pagination || {});
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading finances:', error);
            // Show empty state instead of error
            this.renderFinances([]);
            this.showError('Failed to load financial records. Please try again.');
        }
    }

    renderFinances(finances) {
        const tbody = document.getElementById('financeTableBody');
        const financeTable = document.getElementById('financeTable');
        const noFinanceMessage = document.getElementById('noFinanceMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (finances.length === 0) {
            financeTable.style.display = 'none';
            noFinanceMessage.style.display = 'block';
            return;
        }

        financeTable.style.display = 'block';
        noFinanceMessage.style.display = 'none';

        tbody.innerHTML = finances.map(finance => `
            <tr>
                <td>
                    ${this.formatDate(finance.transaction_date)}
                </td>
                <td>
                    <div>${this.escapeHtml(finance.event_title || 'N/A')}</div>
                </td>
                <td>
                    <span class="badge type-badge ${this.getTypeBadgeClass(finance.type)}">
                        ${this.capitalizeFirst(finance.type)}
                    </span>
                </td>
                <td>
                    ${this.escapeHtml(finance.category)}
                </td>
                <td>
                    <span class="${finance.type === 'income' ? 'amount-positive' : 'amount-negative'}">
                        ${finance.type === 'income' ? '+' : '-'}${this.formatCurrency(Math.abs(finance.amount))}
                    </span>
                </td>
                <td>
                    <span class="badge status-badge ${this.getStatusBadgeClass(finance.status)}">
                        ${this.capitalizeFirst(finance.status)}
                    </span>
                </td>
                <td>
                    <div class="action-buttons">
                        ${this.renderActionButtons(finance)}
                    </div>
                </td>
            </tr>
        `).join('');
    }

    renderActionButtons(finance) {
        let buttons = [];

        // View button (always available)
        buttons.push(`
            <button class="btn btn-sm btn-outline-primary" onclick="financeManager.viewTransaction(${finance.id})" title="View Details">
                <i class="fas fa-eye"></i>
            </button>
        `);

        // Edit button
        buttons.push(`
            <button class="btn btn-sm btn-outline-secondary" onclick="financeManager.editTransaction(${finance.id})" title="Edit Transaction">
                <i class="fas fa-edit"></i>
            </button>
        `);

        // Approve button (for pending transactions)
        if (finance.status === 'pending') {
            buttons.push(`
                <button class="btn btn-sm btn-success" onclick="financeManager.approveTransaction(${finance.id})" title="Approve Transaction">
                    <i class="fas fa-check"></i>
                </button>
            `);
        }

        // Reject button (for pending transactions)
        if (finance.status === 'pending') {
            buttons.push(`
                <button class="btn btn-sm btn-warning" onclick="financeManager.rejectTransaction(${finance.id})" title="Reject Transaction">
                    <i class="fas fa-times"></i>
                </button>
            `);
        }

        // Delete button
        buttons.push(`
            <button class="btn btn-sm btn-outline-danger" onclick="financeManager.deleteTransaction(${finance.id})" title="Delete Transaction">
                <i class="fas fa-trash"></i>
            </button>
        `);

        return buttons.join('');
    }

    renderPagination(pagination) {
        const paginationElement = document.getElementById('pagination');
        
        if (!pagination || pagination.pages <= 1) {
            paginationElement.innerHTML = '';
            return;
        }

        let paginationHTML = '';

        // Previous button
        if (pagination.page > 1) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="financeManager.loadFinances(${pagination.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === pagination.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="financeManager.loadFinances(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (pagination.page < pagination.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="financeManager.loadFinances(${pagination.page + 1})">Next</a>
                </li>
            `;
        }

        paginationElement.innerHTML = paginationHTML;
    }

    handleFilterChange() {
        const type = document.getElementById('typeFilter').value;
        const eventId = document.getElementById('eventFilter').value;
        const status = document.getElementById('statusFilter').value;

        this.currentFilters = {};

        if (type) {
            this.currentFilters.type = type;
        }

        if (eventId) {
            this.currentFilters.event_id = eventId;
        }

        if (status) {
            this.currentFilters.status = status;
        }

        this.loadFinances(1);
    }

    showCreateTransactionModal() {
        this.editingTransactionId = null;
        document.getElementById('transactionModalTitle').textContent = 'Create New Transaction';
        document.getElementById('transactionForm').reset();
        document.getElementById('transactionDate').value = new Date().toISOString().split('T')[0];
        document.getElementById('transactionStatus').value = 'approved';
        
        const modal = new bootstrap.Modal(document.getElementById('transactionModal'));
        modal.show();
    }

    async editTransaction(transactionId) {
        try {
            // For now, we'll use the data from the table since we don't have a getFinance endpoint
            // In a real implementation, you'd fetch the transaction details
            this.editingTransactionId = transactionId;
            
            document.getElementById('transactionModalTitle').textContent = 'Edit Transaction';
            
            // You would normally load the transaction data here
            // const transaction = await apiClient.getFinance(transactionId);
            // Then populate the form fields
            
            const modal = new bootstrap.Modal(document.getElementById('transactionModal'));
            modal.show();
        } catch (error) {
            console.error('Error loading transaction for edit:', error);
            this.showError('Failed to load transaction details.');
        }
    }

    async handleSaveTransaction() {
        try {
            const formData = this.getFormData();
            
            if (!this.validateForm(formData)) {
                return;
            }

            const saveBtn = document.getElementById('saveTransactionBtn');
            const originalText = saveBtn.textContent;
            saveBtn.disabled = true;
            saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Saving...';

            let response;
            if (this.editingTransactionId) {
                response = await apiClient.updateFinance(this.editingTransactionId, formData);
            } else {
                response = await apiClient.createFinance(formData);
            }

            console.log('Transaction saved:', response);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('transactionModal'));
            modal.hide();
            
            // Reload finances and stats
            await this.loadFinances(this.currentPage);
            await this.loadFinanceStats();
            
            this.showSuccess(this.editingTransactionId ? 'Transaction updated successfully!' : 'Transaction created successfully!');
            
        } catch (error) {
            console.error('Error saving transaction:', error);
            this.showError(error.message || 'Failed to save transaction. Please try again.');
        } finally {
            const saveBtn = document.getElementById('saveTransactionBtn');
            saveBtn.disabled = false;
            saveBtn.textContent = 'Save Transaction';
        }
    }

    getFormData() {
        return {
            event_id: parseInt(document.getElementById('transactionEvent').value),
            type: document.getElementById('transactionType').value,
            category: document.getElementById('transactionCategory').value.trim(),
            amount: parseFloat(document.getElementById('transactionAmount').value),
            description: document.getElementById('transactionDescription').value.trim(),
            transaction_date: document.getElementById('transactionDate').value,
            status: document.getElementById('transactionStatus').value
        };
    }

    validateForm(formData) {
        // Basic validation
        if (!formData.event_id || !formData.type || !formData.category || 
            !formData.amount || !formData.description || !formData.transaction_date) {
            this.showError('Please fill in all required fields.');
            return false;
        }

        // Amount validation
        if (formData.amount <= 0) {
            this.showError('Amount must be greater than 0.');
            return false;
        }

        return true;
    }

    async approveTransaction(transactionId) {
        if (!confirm('Are you sure you want to approve this transaction?')) {
            return;
        }

        try {
            await apiClient.approveFinance(transactionId);
            this.showSuccess('Transaction approved successfully!');
            await this.loadFinances(this.currentPage);
            await this.loadFinanceStats();
        } catch (error) {
            console.error('Error approving transaction:', error);
            this.showError('Failed to approve transaction.');
        }
    }

    async rejectTransaction(transactionId) {
        if (!confirm('Are you sure you want to reject this transaction?')) {
            return;
        }

        try {
            await apiClient.rejectFinance(transactionId);
            this.showSuccess('Transaction rejected successfully!');
            await this.loadFinances(this.currentPage);
            await this.loadFinanceStats();
        } catch (error) {
            console.error('Error rejecting transaction:', error);
            this.showError('Failed to reject transaction.');
        }
    }

    async deleteTransaction(transactionId) {
        if (!confirm('Are you sure you want to delete this transaction? This action cannot be undone.')) {
            return;
        }

        try {
            await apiClient.deleteFinance(transactionId);
            this.showSuccess('Transaction deleted successfully!');
            await this.loadFinances(this.currentPage);
            await this.loadFinanceStats();
        } catch (error) {
            console.error('Error deleting transaction:', error);
            this.showError('Failed to delete transaction.');
        }
    }

    async viewTransaction(transactionId) {
        try {
            // For now, show a simple alert since we don't have detailed view
            // In a real implementation, you'd show a detailed modal
            this.showSuccess('View transaction details (feature to be implemented)');
        } catch (error) {
            console.error('Error viewing transaction:', error);
            this.showError('Failed to load transaction details.');
        }
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('financeTable').style.display = 'none';
        document.getElementById('noFinanceMessage').style.display = 'none';
    }

    showError(message) {
        // Simple alert for now - you can enhance this with a toast notification
        alert('Error: ' + message);
    }

    showSuccess(message) {
        // Simple alert for now - you can enhance this with a toast notification
        alert('Success: ' + message);
    }

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    getTypeBadgeClass(type) {
        const classes = {
            'income': 'bg-success',
            'expense': 'bg-danger'
        };
        return classes[type] || 'bg-secondary';
    }

    getStatusBadgeClass(status) {
        const classes = {
            'pending': 'bg-warning',
            'approved': 'bg-success',
            'rejected': 'bg-danger'
        };
        return classes[status] || 'bg-secondary';
    }

    capitalizeFirst(str) {
        if (!str) return '';
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    formatDate(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleDateString();
    }

    formatCurrency(amount) {
        return new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(amount);
    }
}

// Initialize finance manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.financeManager = new FinanceManager();
});