import api from './api';

export const uncertaintyService = {
    calculate: (data) => {
        return api.post('/uncertainty/calculate', data);
    },

    getCalculations: (page = 1) => {
        return api.get(`/uncertainty/calculations?page=${page}`);
    },

    getCalculation: (id) => {
        return api.get(`/uncertainty/calculations/${id}`);
    },

    getCoverageFactors: () => {
        return api.get('/uncertainty/coverage-factors');
    }
};
