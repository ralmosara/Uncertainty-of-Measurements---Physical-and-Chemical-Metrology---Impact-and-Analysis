import api from './api';

export const monteCarloService = {
    simulate: (data) => {
        return api.post('/monte-carlo/simulate', data);
    },

    getDistributions: () => {
        return api.get('/monte-carlo/distributions');
    }
};
