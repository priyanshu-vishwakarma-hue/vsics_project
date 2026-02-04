// Chart.js utility functions for the College Event Management System

class ChartManager {
    constructor() {
        this.charts = {};
    }

    // Initialize all charts on the page
    initAllCharts() {
        this.initEventsByCategoryChart();
        this.initUsersByRoleChart();
        this.initEventsByStatusChart();
        this.initParticipantsByEventChart();
        this.initAttendanceTrendsChart();
        this.initBudgetUtilizationChart();
    }

    // Events by Category Chart (Pie)
    initEventsByCategoryChart() {
        const ctx = document.getElementById('eventsByCategoryChart');
        if (!ctx) return;

        this.charts.eventsByCategory = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['Cultural', 'Sports', 'Technical'],
                datasets: [{
                    data: [15, 12, 15],
                    backgroundColor: ['#ffc107', '#198754', '#0d6efd']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    },
                    title: {
                        display: true,
                        text: 'Events by Category'
                    }
                }
            }
        });
    }

    // Users by Role Chart (Bar)
    initUsersByRoleChart() {
        const ctx = document.getElementById('usersByRoleChart');
        if (!ctx) return;

        this.charts.usersByRole = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Admin', 'Coordinator', 'Volunteer', 'Participant'],
                datasets: [{
                    label: 'User Count',
                    data: [3, 12, 45, 196],
                    backgroundColor: '#0d6efd'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    },
                    title: {
                        display: true,
                        text: 'Users by Role'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    // Events by Status Chart (Pie)
    initEventsByStatusChart() {
        const ctx = document.getElementById('eventsByStatusChart');
        if (!ctx) return;

        this.charts.eventsByStatus = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['Approved', 'Pending', 'Completed', 'Cancelled'],
                datasets: [{
                    data: [5, 3, 2, 1],
                    backgroundColor: ['#198754', '#ffc107', '#0d6efd', '#dc3545']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    },
                    title: {
                        display: true,
                        text: 'Events by Status'
                    }
                }
            }
        });
    }

    // Participants by Event Chart (Bar)
    initParticipantsByEventChart() {
        const ctx = document.getElementById('participantsByEventChart');
        if (!ctx) return;

        this.charts.participantsByEvent = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Cultural Fest', 'Tech Symposium', 'Sports Tournament', 'Art Exhibition'],
                datasets: [{
                    label: 'Participants',
                    data: [120, 85, 65, 40],
                    backgroundColor: '#0d6efd'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    },
                    title: {
                        display: true,
                        text: 'Participants by Event'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    // Attendance Trends Chart (Line)
    initAttendanceTrendsChart() {
        const ctx = document.getElementById('attendanceTrendsChart');
        if (!ctx) return;

        this.charts.attendanceTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                datasets: [{
                    label: 'Attendance',
                    data: [65, 59, 80, 81, 56, 55, 40, 48, 76, 85, 92, 97],
                    fill: false,
                    borderColor: 'rgb(75, 192, 192)',
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Monthly Attendance Trends'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    // Budget Utilization Chart (Doughnut)
    initBudgetUtilizationChart() {
        const ctx = document.getElementById('budgetUtilizationChart');
        if (!ctx) return;

        this.charts.budgetUtilization = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Used', 'Remaining'],
                datasets: [{
                    data: [75, 25],
                    backgroundColor: ['#dc3545', '#198754']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    },
                    title: {
                        display: true,
                        text: 'Budget Utilization'
                    }
                }
            }
        });
    }

    // Update chart data dynamically
    updateChart(chartId, newData) {
        if (this.charts[chartId]) {
            this.charts[chartId].data = newData;
            this.charts[chartId].update();
        }
    }

    // Destroy a specific chart
    destroyChart(chartId) {
        if (this.charts[chartId]) {
            this.charts[chartId].destroy();
            delete this.charts[chartId];
        }
    }

    // Destroy all charts
    destroyAllCharts() {
        Object.keys(this.charts).forEach(chartId => {
            this.destroyChart(chartId);
        });
    }
}

// Initialize chart manager when the page loads
document.addEventListener('DOMContentLoaded', function() {
    window.chartManager = new ChartManager();
    chartManager.initAllCharts();
});