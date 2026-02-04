class AnalyticsManager {
    constructor() {
        this.charts = {};
        this.dateRange = {
            from: null,
            to: null
        };
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadAllAnalytics();
    }

    bindEvents() {
        // Date range selector
        document.getElementById('dateRangeBtn').addEventListener('click', () => this.applyDateRange());
        document.getElementById('resetDateBtn').addEventListener('click', () => this.resetDateRange());
        
        // Refresh button
        document.getElementById('refreshBtn').addEventListener('click', () => this.loadAllAnalytics());
    }

    async loadAllAnalytics() {
        try {
            this.showLoading();
            
            // Load all analytics data in parallel
            const [eventsData, usersData, attendanceData, financeData, dashboardData] = await Promise.all([
                apiClient.getEventsAnalytics(this.getDateFilters()),
                apiClient.getUsersAnalytics(),
                apiClient.getAttendanceAnalytics(),
                apiClient.getFinanceAnalytics(),
                apiClient.getDashboardAnalytics()
            ]);

            console.log('Analytics data loaded:', { eventsData, usersData, attendanceData, financeData, dashboardData });

            // Render all charts and stats
            this.renderKeyMetrics(dashboardData.key_metrics);
            this.renderEventsByCategory(eventsData.by_category);
            this.renderMonthlyTrends(eventsData.monthly_trends);
            this.renderUserGrowth(usersData.user_growth);
            this.renderAttendanceRate(attendanceData);
            this.renderFinancialOverview(financeData);

            this.hideLoading();

        } catch (error) {
            console.error('Error loading analytics:', error);
            this.showError('Failed to load analytics data. Please try again.');
            this.hideLoading();
        }
    }

    getDateFilters() {
        const filters = {};
        if (this.dateRange.from) {
            filters.date_from = this.dateRange.from;
        }
        if (this.dateRange.to) {
            filters.date_to = this.dateRange.to;
        }
        return filters;
    }

    renderKeyMetrics(metrics) {
        if (!metrics) return;

        document.getElementById('totalEvents').textContent = metrics.total_events || 0;
        document.getElementById('totalUsers').textContent = metrics.total_users || 0;
        document.getElementById('totalCertificates').textContent = metrics.total_certificates || 0;
        document.getElementById('upcomingEvents').textContent = metrics.upcoming_events || 0;
    }

    renderEventsByCategory(categoryData) {
        const ctx = document.getElementById('eventsByCategoryChart');
        if (!ctx || !categoryData) return;

        // Destroy existing chart if it exists
        if (this.charts.eventsCategory) {
            this.charts.eventsCategory.destroy();
        }

        const labels = categoryData.map(item => this.capitalizeFirst(item.category));
        const data = categoryData.map(item => item.count);
        const colors = ['#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b', '#6f42c1'];

        this.charts.eventsCategory = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: colors.slice(0, data.length),
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((context.parsed / total) * 100).toFixed(1);
                                return `${context.label}: ${context.parsed} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    }

    renderMonthlyTrends(trendsData) {
        const ctx = document.getElementById('monthlyTrendsChart');
        if (!ctx || !trendsData) return;

        // Destroy existing chart if it exists
        if (this.charts.monthlyTrends) {
            this.charts.monthlyTrends.destroy();
        }

        const labels = trendsData.map(item => item.month_name || item.month);
        const data = trendsData.map(item => item.events_count);

        this.charts.monthlyTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Events',
                    data: data,
                    borderColor: '#4e73df',
                    backgroundColor: 'rgba(78, 115, 223, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#4e73df',
                    pointBorderColor: '#ffffff',
                    pointBorderWidth: 2,
                    pointRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    }

    renderUserGrowth(growthData) {
        const ctx = document.getElementById('userGrowthChart');
        if (!ctx || !growthData) return;

        // Destroy existing chart if it exists
        if (this.charts.userGrowth) {
            this.charts.userGrowth.destroy();
        }

        const labels = growthData.map(item => item.month_name || item.month);
        const newUsers = growthData.map(item => item.new_users);
        const totalUsers = growthData.map(item => item.total_users);

        this.charts.userGrowth = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'New Users',
                        data: newUsers,
                        backgroundColor: '#1cc88a',
                        borderColor: '#1cc88a',
                        borderWidth: 1
                    },
                    {
                        label: 'Total Users',
                        data: totalUsers,
                        type: 'line',
                        borderColor: '#36b9cc',
                        backgroundColor: 'rgba(54, 185, 204, 0.1)',
                        borderWidth: 3,
                        fill: false,
                        tension: 0.4,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'New Users'
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Total Users'
                        },
                        grid: {
                            drawOnChartArea: false,
                        },
                    }
                }
            }
        });
    }

    renderAttendanceRate(attendanceData) {
        const ctx = document.getElementById('attendanceChart');
        if (!ctx || !attendanceData) return;

        // Destroy existing chart if it exists
        if (this.charts.attendance) {
            this.charts.attendance.destroy();
        }

        const data = [
            attendanceData.attended_count || 0,
            attendanceData.absent_count || 0,
            attendanceData.late_count || 0
        ];

        this.charts.attendance = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['Present', 'Absent', 'Late'],
                datasets: [{
                    data: data,
                    backgroundColor: ['#1cc88a', '#e74a3b', '#f6c23e'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = total > 0 ? ((context.parsed / total) * 100).toFixed(1) : 0;
                                return `${context.label}: ${context.parsed} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });

        // Update attendance rate display
        const attendanceRate = attendanceData.overall_attendance_rate || 0;
        document.getElementById('attendanceRate').textContent = `${attendanceRate}%`;
    }

    renderFinancialOverview(financeData) {
        const ctx = document.getElementById('financialChart');
        if (!ctx || !financeData) return;

        // Destroy existing chart if it exists
        if (this.charts.financial) {
            this.charts.financial.destroy();
        }

        const monthlyData = financeData.monthly_trends || [];
        const labels = monthlyData.map(item => item.month_name);
        const revenue = monthlyData.map(item => item.revenue);
        const expenses = monthlyData.map(item => item.expenses);
        const profit = monthlyData.map(item => item.profit);

        this.charts.financial = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Revenue',
                        data: revenue,
                        backgroundColor: '#1cc88a',
                        borderColor: '#1cc88a',
                        borderWidth: 1
                    },
                    {
                        label: 'Expenses',
                        data: expenses,
                        backgroundColor: '#e74a3b',
                        borderColor: '#e74a3b',
                        borderWidth: 1
                    },
                    {
                        label: 'Profit',
                        data: profit,
                        type: 'line',
                        borderColor: '#4e73df',
                        backgroundColor: 'rgba(78, 115, 223, 0.1)',
                        borderWidth: 3,
                        fill: false,
                        tension: 0.4,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Amount (₹)'
                        },
                        ticks: {
                            callback: function(value) {
                                return '₹' + value.toLocaleString();
                            }
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        title: {
                            display: true,
                            text: 'Profit (₹)'
                        },
                        grid: {
                            drawOnChartArea: false,
                        },
                        ticks: {
                            callback: function(value) {
                                return '₹' + value.toLocaleString();
                            }
                        }
                    }
                }
            }
        });

        // Update financial summary
        document.getElementById('totalRevenue').textContent = this.formatCurrency(financeData.total_revenue || 0);
        document.getElementById('totalExpenses').textContent = this.formatCurrency(financeData.total_expenses || 0);
        document.getElementById('netProfit').textContent = this.formatCurrency(financeData.net_profit || 0);
        document.getElementById('profitMargin').textContent = `${financeData.profit_margin || 0}%`;
    }

    applyDateRange() {
        const dateFrom = document.getElementById('dateFrom').value;
        const dateTo = document.getElementById('dateTo').value;

        if (dateFrom && dateTo && dateFrom > dateTo) {
            this.showError('Start date must be before end date.');
            return;
        }

        this.dateRange.from = dateFrom || null;
        this.dateRange.to = dateTo || null;

        // Update date range display
        this.updateDateRangeDisplay();

        // Reload analytics with new date range
        this.loadAllAnalytics();
    }

    resetDateRange() {
        this.dateRange.from = null;
        this.dateRange.to = null;
        
        document.getElementById('dateFrom').value = '';
        document.getElementById('dateTo').value = '';
        
        this.updateDateRangeDisplay();
        this.loadAllAnalytics();
    }

    updateDateRangeDisplay() {
        const display = document.getElementById('dateRangeDisplay');
        if (this.dateRange.from || this.dateRange.to) {
            const fromText = this.dateRange.from ? this.formatDate(this.dateRange.from) : 'Start';
            const toText = this.dateRange.to ? this.formatDate(this.dateRange.to) : 'End';
            display.textContent = `Date Range: ${fromText} - ${toText}`;
            display.style.display = 'block';
        } else {
            display.style.display = 'none';
        }
    }

    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('analyticsContent').style.opacity = '0.5';
    }

    hideLoading() {
        document.getElementById('loadingSpinner').style.display = 'none';
        document.getElementById('analyticsContent').style.opacity = '1';
    }

    showError(message) {
        // Simple alert for now - you can enhance this with a toast notification
        alert('Error: ' + message);
    }

    showSuccess(message) {
        // Simple alert for now - you can enhance this with a toast notification
        alert('Success: ' + message);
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

    // Cleanup method to destroy all charts
    destroy() {
        Object.values(this.charts).forEach(chart => {
            if (chart && typeof chart.destroy === 'function') {
                chart.destroy();
            }
        });
        this.charts = {};
    }
}

// Initialize analytics manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.analyticsManager = new AnalyticsManager();
});

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (window.analyticsManager) {
        window.analyticsManager.destroy();
    }
});