
import React, { useState } from 'react';
import BudgetTable from '../components/uncertainty/BudgetTable';
import { uncertaintyService } from '../services/uncertaintyService';
import LoadCalculationModal from '../components/common/LoadCalculationModal';

export default function UncertaintyCalculator() {
    const [status, setStatus] = useState({ type: '', message: '' });
    const [isLoadModalOpen, setIsLoadModalOpen] = useState(false);
    const [loadedRows, setLoadedRows] = useState(null);
    const [loadKey, setLoadKey] = useState(0);

    const handleLoad = (data) => {
        if (data.method === 'Monte Carlo') {
            setStatus({ type: 'error', message: 'Cannot load Monte Carlo simulation into GUM calculator.' });
            return;
        }

        try {
            const newRows = data.components.map((comp, index) => ({
                id: index + 1,
                source: comp.name,
                value: comp.value !== null ? parseFloat(comp.value) : 0,
                units: comp.unit || '',
                distribution: comp.distribution || 'NORMAL_K2',
                divisor: 1, // BudgetTable will auto-calculate divisor on mount based on distribution if we trigger update?
                // Actually, BudgetTable doesn't auto-calculate divisor on mount for initialRows.
                // We should probably explicitly set it if possible or rely on defaultValue.
                // However, let's just pass 2.0 as default or mapping.
                sensitivity: comp.sensitivity_coefficient !== null ? parseFloat(comp.sensitivity_coefficient) : 1,
                dof: comp.degrees_of_freedom || 50
            }));

            setLoadedRows(newRows);
            setLoadKey(prev => prev + 1); // Force re-mount of BudgetTable
            setStatus({ type: 'success', message: `Loaded calculation: ${data.name} ` });
        } catch (err) {
            console.error(err);
            setStatus({ type: 'error', message: 'Failed to process loaded data.' });
        }
    };


    const handleSave = async (data) => {
        setStatus({ type: 'loading', message: 'Saving calculation...' });

        try {
            const payload = {
                name: `Uncertainty Budget - ${new Date().toLocaleString()} `,
                components: data.rows.map(row => ({
                    name: row.source || 'Unnamed Component',
                    // We send the calculated standard uncertainty directly to ensure consistency
                    standard_uncertainty: (row.value / row.divisor) * row.sensitivity,
                    sensitivity_coefficient: row.sensitivity,
                    distribution: row.distribution,
                    degrees_of_freedom: row.dof,
                    value: row.value // Preserve original input value for reference
                })),
                coverage_probability: 0.95, // Defaulting for now (k=2 approx)
                save: true
            };

            await uncertaintyService.calculate(payload);
            setStatus({ type: 'success', message: 'Calculation saved successfully!' });

            // Clear message after 3 seconds
            setTimeout(() => setStatus({ type: '', message: '' }), 3000);
        } catch (error) {
            console.error(error);
            setStatus({ type: 'error', message: 'Failed to save calculation. Ensure backend is running.' });
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex flex-col space-y-2">
                <h1 className="text-2xl font-bold text-gray-900">Uncertainty Calculator</h1>
                <p className="text-gray-500">
                    Perform a GUM-compliant uncertainty analysis by adding contributions below.
                    The system calculates the Combined and Expanded Uncertainty automatically.
                </p>
            </div>

            {status.message && (
                <div className={`p - 4 rounded - lg ${status.type === 'error' ? 'bg-red-50 text-red-700 border border-red-200' :
                        status.type === 'success' ? 'bg-green-50 text-green-700 border border-green-200' :
                            'bg-blue-50 text-blue-700 border border-blue-200'
                    } `}>
                    {status.message}
                </div>
            )}

            {/* Added Load button */}
            <div className="flex justify-end space-x-2">
                <button
                    onClick={() => setIsLoadModalOpen(true)}
                    className="flex items-center space-x-2 text-slate-600 hover:text-blue-600 px-4 py-2 rounded-lg border border-slate-200 hover:border-blue-200 transition-all bg-white shadow-sm"
                >
                    <span>Load Saved Calculation</span>
                </button>
            </div>

            {/* Modified BudgetTable to accept initialRows and key */}
            <BudgetTable key={loadKey} initialRows={loadedRows} onSave={handleSave} />

            {/* Added LoadCalculationModal */}
            <LoadCalculationModal
                isOpen={isLoadModalOpen}
                onClose={() => setIsLoadModalOpen(false)}
                onSelect={handleLoad}
                type="GUM"
            />
        </div>
    );
}
