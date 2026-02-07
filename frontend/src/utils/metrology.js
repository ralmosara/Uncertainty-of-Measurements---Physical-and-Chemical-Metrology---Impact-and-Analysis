/**
 * Metrology utility functions for Uncertainty Analysis
 */

export const DISTRIBUTIONS = {
    NORMAL_K1: { label: 'Normal (k=1)', divisor: 1.0 },
    NORMAL_K2: { label: 'Normal (k=2)', divisor: 2.0 },
    RECTANGULAR: { label: 'Rectangular', divisor: Math.sqrt(3) }, // ~1.732
    TRIANGULAR: { label: 'Triangular', divisor: Math.sqrt(6) },   // ~2.449
    U_SHAPED: { label: 'U-Shaped', divisor: Math.sqrt(2) }        // ~1.414
};

export const calculateStandardUncertainty = (value, divisor, sensitivity = 1) => {
    if (!divisor || divisor === 0) return 0;
    return (value / divisor) * sensitivity;
};

export const calculateCombinedUncertainty = (contributions) => {
    const sumSquares = contributions.reduce((acc, val) => acc + (val * val), 0);
    return Math.sqrt(sumSquares);
};

export const calculateExpandedUncertainty = (combined, k = 2) => {
    return combined * k;
};
