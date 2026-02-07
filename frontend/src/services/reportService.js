import api from './api';

export const reportService = {
    // List all reports
    getReports: (page = 1, { type, startDate, endDate } = {}) => {
        const params = { page };
        if (type) params.type = type;
        if (startDate) params.start_date = startDate;
        if (endDate) params.end_date = endDate;
        return api.get('/reports', { params });
    },

    // Generate Uncertainty Budget Report
    generateUncertaintyBudget: (calculationId, format = 'pdf', filename = '') => {
        return api.post('/reports/uncertainty-budget', {
            calculation_id: calculationId,
            format,
            filename
        });
    },

    // Generate Monte Carlo Report
    generateMonteCarloReport: (calculationId, filename = '') => {
        return api.post('/reports/monte-carlo', {
            calculation_id: calculationId,
            filename
        });
    },

    // Download Report
    downloadReport: (id) => {
        // For download, we usually construct a direct URL or use blob
        // API returns a download_url, we can use that directly in <a> tag
        // But if we need auth headers, we might need blob.
        // Given the API design, let's just return the download URL helper or trigger it.
        return `/api/v1/reports/${id}/download`;
    },

    // Delete Report
    deleteReport: (id) => {
        return api.delete(`/reports/${id}`);
    }
};
