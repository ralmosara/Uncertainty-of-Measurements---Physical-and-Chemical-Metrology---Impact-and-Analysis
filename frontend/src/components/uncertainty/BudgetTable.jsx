import React, { useState, useEffect } from 'react';
import { Plus, Trash2, HelpCircle, Save } from 'lucide-react';
import { DISTRIBUTIONS, calculateStandardUncertainty, calculateCombinedUncertainty, calculateExpandedUncertainty } from '../../utils/metrology';

const InitialRow = {
    id: 1,
    source: '',
    value: 0,
    units: '',
    distribution: 'NORMAL_K2',
    divisor: 2.0,
    sensitivity: 1,
    dof: 50 // degrees of freedom, default large
};

export default function BudgetTable({ onSave, initialRows }) {
    const [rows, setRows] = useState(initialRows || [InitialRow]);
    const [combinedUncertainty, setCombinedUncertainty] = useState(0);
    const [expandedUncertainty, setExpandedUncertainty] = useState(0);
    const [coverageFactor, setCoverageFactor] = useState(2);

    // Recalculate totals whenever rows change
    useEffect(() => {
        const contributions = rows.map(row =>
            calculateStandardUncertainty(row.value, row.divisor, row.sensitivity)
        );
        const combined = calculateCombinedUncertainty(contributions);
        setCombinedUncertainty(combined);
        setExpandedUncertainty(calculateExpandedUncertainty(combined, coverageFactor));
    }, [rows, coverageFactor]);

    const handleRowChange = (id, field, value) => {
        setRows(rows.map(row => {
            if (row.id !== id) return row;

            const updates = { [field]: value };

            // Auto-update divisor if distribution changes
            if (field === 'distribution') {
                const dist = DISTRIBUTIONS[value];
                if (dist) updates.divisor = dist.divisor;
            }

            return { ...row, ...updates };
        }));
    };

    const addRow = () => {
        const newId = Math.max(...rows.map(r => r.id), 0) + 1;
        setRows([...rows, { ...InitialRow, id: newId }]);
    };

    const deleteRow = (id) => {
        if (rows.length > 1) {
            setRows(rows.filter(row => row.id !== id));
        }
    };

    return (
        <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
                <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                    <h2 className="text-lg font-semibold text-slate-800">Uncertainty Budget</h2>
                    <div className="flex items-center space-x-2">
                        <label className="text-sm text-slate-600">Coverage Factor (k):</label>
                        <input
                            type="number"
                            value={coverageFactor}
                            onChange={(e) => setCoverageFactor(parseFloat(e.target.value))}
                            className="w-16 p-1 border rounded text-center"
                            step="0.01"
                        />
                    </div>
                </div>

                <div className="overflow-x-auto">
                    <table className="w-full text-sm text-left">
                        <thead className="bg-slate-50 text-slate-600 font-medium border-b border-slate-200">
                            <tr>
                                <th className="px-4 py-3">Source of Uncertainty</th>
                                <th className="px-4 py-3 w-32">Value (±)</th>
                                <th className="px-4 py-3 w-24">Units</th>
                                <th className="px-4 py-3 w-40">Distribution</th>
                                <th className="px-4 py-3 w-24">Divisor</th>
                                <th className="px-4 py-3 w-24">Sens. Coeff.</th>
                                <th className="px-4 py-3 w-32 text-right">Std. Unc.</th>
                                <th className="px-4 py-3 w-16"></th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                            {rows.map((row) => {
                                const stdUnc = calculateStandardUncertainty(row.value, row.divisor, row.sensitivity);
                                return (
                                    <tr key={row.id} className="hover:bg-slate-50 transition-colors">
                                        <td className="px-4 py-2">
                                            <input
                                                type="text"
                                                value={row.source}
                                                onChange={(e) => handleRowChange(row.id, 'source', e.target.value)}
                                                placeholder="e.g. Repeatability"
                                                className="w-full bg-transparent focus:outline-none border-b border-transparent focus:border-blue-500 px-1"
                                            />
                                        </td>
                                        <td className="px-4 py-2">
                                            <input
                                                type="number"
                                                step="any"
                                                value={row.value}
                                                onChange={(e) => handleRowChange(row.id, 'value', parseFloat(e.target.value) || 0)}
                                                className="w-full bg-slate-50 border border-slate-200 rounded px-2 py-1 focus:ring-2 focus:ring-blue-500 outline-none"
                                            />
                                        </td>
                                        <td className="px-4 py-2">
                                            <input
                                                type="text"
                                                value={row.units}
                                                onChange={(e) => handleRowChange(row.id, 'units', e.target.value)}
                                                className="w-full bg-transparent focus:outline-none px-1"
                                            />
                                        </td>
                                        <td className="px-4 py-2">
                                            <select
                                                value={row.distribution}
                                                onChange={(e) => handleRowChange(row.id, 'distribution', e.target.value)}
                                                className="w-full bg-transparent focus:outline-none cursor-pointer"
                                            >
                                                {Object.entries(DISTRIBUTIONS).map(([key, config]) => (
                                                    <option key={key} value={key}>{config.label}</option>
                                                ))}
                                            </select>
                                        </td>
                                        <td className="px-4 py-2 text-slate-500">
                                            {row.divisor.toFixed(4)}
                                        </td>
                                        <td className="px-4 py-2">
                                            <input
                                                type="number"
                                                step="any"
                                                value={row.sensitivity}
                                                onChange={(e) => handleRowChange(row.id, 'sensitivity', parseFloat(e.target.value) || 1)}
                                                className="w-full bg-slate-50 border border-slate-200 rounded px-2 py-1 focus:ring-2 focus:ring-blue-500 outline-none"
                                            />
                                        </td>
                                        <td className="px-4 py-2 text-right font-mono font-medium text-slate-700">
                                            {stdUnc.toExponential(3)}
                                        </td>
                                        <td className="px-4 py-2 text-center">
                                            <button
                                                onClick={() => deleteRow(row.id)}
                                                className="text-slate-400 hover:text-red-500 transition-colors p-1"
                                                title="Delete Row"
                                            >
                                                <Trash2 size={16} />
                                            </button>
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                        <tfoot className="bg-slate-50 border-t border-slate-200 font-semibold text-slate-800">
                            <tr>
                                <td colSpan="6" className="px-4 py-3 text-right">Combined Standard Uncertainty (uc):</td>
                                <td className="px-4 py-3 text-right font-mono text-blue-600">{combinedUncertainty.toExponential(3)}</td>
                                <td></td>
                            </tr>
                            <tr>
                                <td colSpan="6" className="px-4 py-3 text-right">Expanded Uncertainty (U, k={coverageFactor}):</td>
                                <td className="px-4 py-3 text-right font-mono text-emerald-600">{expandedUncertainty.toExponential(3)}</td>
                                <td></td>
                            </tr>
                        </tfoot>
                    </table>
                </div>

                <div className="p-4 border-t border-slate-100 bg-slate-50 flex justify-between items-center">
                    <button
                        onClick={addRow}
                        className="flex items-center space-x-2 text-blue-600 hover:text-blue-700 font-medium transition-colors"
                    >
                        <Plus size={18} />
                        <span>Add Uncertainty Source</span>
                    </button>

                    {onSave && (
                        <button
                            onClick={() => onSave({ rows, coverageFactor, combinedUncertainty, expandedUncertainty })}
                            className="flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors shadow-sm"
                        >
                            <Save size={18} />
                            <span>Save Calculation</span>
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
}
