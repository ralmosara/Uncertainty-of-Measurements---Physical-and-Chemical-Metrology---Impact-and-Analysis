import React, { useState } from 'react';
import { Play, RotateCcw, Plus, Trash2, BarChart2 } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';
import { monteCarloService } from '../services/monteCarloService';
import LoadCalculationModal from '../components/common/LoadCalculationModal';

const DISTRIBUTIONS = [
    { value: 'normal', label: 'Normal (Gaussian)', params: ['mean', 'std'] },
    { value: 'uniform', label: 'Uniform (Rectangular)', params: ['low', 'high'] },
    { value: 'triangular', label: 'Triangular', params: ['left', 'mode', 'right'] }
];

export default function MonteCarloPage() {
    const [formula, setFormula] = useState('x + y');
    const [variables, setVariables] = useState([
        { name: 'x', distribution: 'normal', params: { mean: 10, std: 0.1 } },
        { name: 'y', distribution: 'normal', params: { mean: 5, std: 0.05 } }
    ]);
    const [iterations, setIterations] = useState(10000);
    const [results, setResults] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const [isLoadModalOpen, setIsLoadModalOpen] = useState(false);

    const handleLoad = (data) => {
        if (data.method !== 'Monte Carlo') {
            setError('Cannot load GUM calculation into Monte Carlo simulator.');
            return;
        }

        // Load formula
        if (data.formula) setFormula(data.formula);

        // Load iterations
        if (data.monte_carlo_iterations) setIterations(data.monte_carlo_iterations);

        // Load variables (requires backend support for input_variables!)
        // We added input_variables to monte_carlo_results in backend.
        if (data.monte_carlo_results && data.monte_carlo_results.input_variables) {
            const inputVars = data.monte_carlo_results.input_variables;
            const newVars = Object.entries(inputVars).map(([name, config]) => ({
                name,
                distribution: config.distribution,
                params: config.params || config // handle structure
            }));
            setVariables(newVars);
        } else {
            // Fallback or error?
            // If we can't recover inputs, we can't really "load" the configuration for re-running.
            // We can only show results.
            setError('Loaded calculation does not contain input configuration (legacy data?).');
        }

        // Load results if available
        if (data.monte_carlo_results && data.monte_carlo_results.histogram) {
            setResults({
                ...data.monte_carlo_results, // has histogram, statistics, intervals
                iterations: data.monte_carlo_iterations
            });
        }
    };


    const handleRunSimulation = async () => {
        setLoading(true);
        setError('');
        setResults(null);

        try {
            // Transform variables array to object format expected by API
            const variablesMap = {};
            variables.forEach(v => {
                variablesMap[v.name] = {
                    distribution: v.distribution,
                    params: v.params
                };
            });

            const payload = {
                formula,
                variables: variablesMap,
                iterations,
                save: true
            };

            const response = await monteCarloService.simulate(payload);
            setResults(response.data);
        } catch (err) {
            console.error(err);
            setError(err.message || 'Simulation failed. Check your formula and parameters.');
        } finally {
            setLoading(false);
        }
    };

    const addVariable = () => {
        setVariables([...variables, { name: 'z', distribution: 'normal', params: { mean: 0, std: 1 } }]);
    };

    const removeVariable = (index) => {
        setVariables(variables.filter((_, i) => i !== index));
    };

    const updateVariable = (index, field, value) => {
        const newVars = [...variables];
        newVars[index][field] = value;

        // Reset params if distribution changes
        if (field === 'distribution') {
            const dist = DISTRIBUTIONS.find(d => d.value === value);
            const newParams = {};
            dist.params.forEach(p => newParams[p] = 0);
            newVars[index].params = newParams;
        }

        setVariables(newVars);
    };

    const updateParam = (varIndex, param, value) => {
        const newVars = [...variables];
        newVars[varIndex].params = {
            ...newVars[varIndex].params,
            [param]: parseFloat(value) || 0
        };
        setVariables(newVars);
    };

    // Prepare chart data
    const chartData = results?.histogram ? results.histogram.bin_edges.slice(0, -1).map((edge, i) => ({
        value: parseFloat(edge.toFixed(4)),
        count: results.histogram.counts[i]
    })) : [];

    return (
        <div className="space-y-6">
            <div className="flex flex-col space-y-2">
                <h1 className="text-2xl font-bold text-gray-900">Monte Carlo Simulation</h1>
                <p className="text-gray-500">
                    Simulate uncertainty propagation using random sampling.
                    Define your measurement model and input distributions below.
                </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Configuration Panel */}
                <div className="lg:col-span-1 space-y-6">
                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-4">
                        <div className="flex justify-between items-center">
                            <h2 className="font-semibold text-slate-800">Configuration</h2>
                            <button
                                onClick={() => setIsLoadModalOpen(true)}
                                className="text-xs text-blue-600 hover:underline"
                            >
                                Load Saved
                            </button>
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Measurement Model (Formula)</label>
                            <input
                                type="text"
                                value={formula}
                                onChange={(e) => setFormula(e.target.value)}
                                className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 font-mono text-sm focus:ring-2 focus:ring-blue-500 outline-none"
                                placeholder="e.g. x + y * z"
                            />
                            <p className="text-xs text-slate-400">Use variable names defined below.</p>
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Iterations</label>
                            <select
                                value={iterations}
                                onChange={(e) => setIterations(parseInt(e.target.value))}
                                className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 outline-none"
                            >
                                <option value="1000">1,000 (Fast)</option>
                                <option value="10000">10,000 (Standard)</option>
                                <option value="100000">100,000 (High Precision)</option>
                            </select>
                        </div>

                        <button
                            onClick={handleRunSimulation}
                            disabled={loading}
                            className={`w-full flex items-center justify-center space-x-2 py-3 rounded-lg text-white font-medium transition-all ${loading ? 'bg-blue-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 shadow-md hover:shadow-lg'
                                }`}
                        >
                            {loading ? (
                                <span>Running Simulation...</span>
                            ) : (
                                <>
                                    <Play size={18} fill="currentColor" />
                                    <span>Run Simulation</span>
                                </>
                            )}
                        </button>
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-4">
                        <div className="flex justify-between items-center">
                            <h2 className="font-semibold text-slate-800">Input Variables</h2>
                            <button onClick={addVariable} className="text-blue-600 hover:bg-blue-50 p-1 rounded transition-colors">
                                <Plus size={18} />
                            </button>
                        </div>

                        <div className="space-y-4">
                            {variables.map((variable, idx) => {
                                const distConfig = DISTRIBUTIONS.find(d => d.value === variable.distribution);
                                return (
                                    <div key={idx} className="bg-slate-50 p-4 rounded-lg border border-slate-100 relative group">
                                        {variables.length > 1 && (
                                            <button
                                                onClick={() => removeVariable(idx)}
                                                className="absolute top-2 right-2 text-slate-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition-opacity"
                                            >
                                                <Trash2 size={14} />
                                            </button>
                                        )}

                                        <div className="grid grid-cols-2 gap-3 mb-3">
                                            <div>
                                                <label className="text-xs font-medium text-slate-500">Name</label>
                                                <input
                                                    type="text"
                                                    value={variable.name}
                                                    onChange={(e) => updateVariable(idx, 'name', e.target.value)}
                                                    className="w-full bg-white border border-slate-200 rounded px-2 py-1 text-sm outline-none focus:border-blue-500"
                                                />
                                            </div>
                                            <div>
                                                <label className="text-xs font-medium text-slate-500">Distribution</label>
                                                <select
                                                    value={variable.distribution}
                                                    onChange={(e) => updateVariable(idx, 'distribution', e.target.value)}
                                                    className="w-full bg-white border border-slate-200 rounded px-2 py-1 text-sm outline-none focus:border-blue-500"
                                                >
                                                    {DISTRIBUTIONS.map(d => (
                                                        <option key={d.value} value={d.value}>{d.label}</option>
                                                    ))}
                                                </select>
                                            </div>
                                        </div>

                                        <div className="grid grid-cols-2 gap-3">
                                            {distConfig?.params.map(param => (
                                                <div key={param}>
                                                    <label className="text-xs font-medium text-slate-500 capitalize">{param}</label>
                                                    <input
                                                        type="number"
                                                        step="any"
                                                        value={variable.params[param]}
                                                        onChange={(e) => updateParam(idx, param, e.target.value)}
                                                        className="w-full bg-white border border-slate-200 rounded px-2 py-1 text-sm outline-none focus:border-blue-500"
                                                    />
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </div>
                </div>

                {/* Results Panel */}
                <div className="lg:col-span-2 space-y-6">
                    {error && (
                        <div className="bg-red-50 text-red-700 p-4 rounded-lg border border-red-200 flex items-center space-x-3">
                            <RotateCcw size={20} />
                            <span>{error}</span>
                        </div>
                    )}

                    {!results && !loading && !error && (
                        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-12 flex flex-col items-center justify-center text-slate-400 min-h-[400px]">
                            <BarChart2 size={48} className="mb-4 opacity-50" />
                            <p className="text-lg font-medium">Ready to Simulate</p>
                            <p className="text-sm">Configure your model and click Run to see results.</p>
                        </div>
                    )}

                    {results && (
                        <>
                            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                                <h2 className="font-semibold text-slate-800 mb-6 font-mono text-sm">
                                    Distribution Histogram (N={results.iterations.toLocaleString()})
                                </h2>
                                <div className="h-[350px] w-full">
                                    <ResponsiveContainer width="100%" height="100%">
                                        <BarChart data={chartData}>
                                            <CartesianGrid strokeDasharray="3 3" vertical={false} />
                                            <XAxis
                                                dataKey="value"
                                                tickFormatter={(val) => val.toFixed(2)}
                                                label={{ value: 'Output Value', position: 'insideBottom', offset: -5 }}
                                                tick={{ fontSize: 12 }}
                                            />
                                            <YAxis tick={{ fontSize: 12 }} />
                                            <Tooltip
                                                formatter={(value) => [value.toFixed(4), 'Probability Density']}
                                                labelFormatter={(label) => `Value: ${parseFloat(label).toFixed(4)}`}
                                            />
                                            <ReferenceLine x={results.statistics.mean} stroke="#2563eb" strokeDasharray="3 3" label="Mean" />
                                            <Bar dataKey="count" fill="#60a5fa" name="Frequency" />
                                        </BarChart>
                                    </ResponsiveContainer>
                                </div>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                                    <h3 className="font-semibold text-slate-800 mb-4">Statistics</h3>
                                    <div className="space-y-3">
                                        <div className="flex justify-between border-b border-slate-50 pb-2">
                                            <span className="text-slate-500">Mean</span>
                                            <span className="font-mono font-medium">{results.statistics.mean.toFixed(6)}</span>
                                        </div>
                                        <div className="flex justify-between border-b border-slate-50 pb-2">
                                            <span className="text-slate-500">Standard Deviation</span>
                                            <span className="font-mono font-medium">{results.statistics.standard_deviation.toFixed(6)}</span>
                                        </div>
                                        <div className="flex justify-between border-b border-slate-50 pb-2">
                                            <span className="text-slate-500">Skewness</span>
                                            <span className="font-mono font-medium">{results.statistics.skewness.toFixed(4)}</span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-slate-500">Kurtosis</span>
                                            <span className="font-mono font-medium">{results.statistics.kurtosis.toFixed(4)}</span>
                                        </div>
                                    </div>
                                </div>

                                <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                                    <h3 className="font-semibold text-slate-800 mb-4">Uncertainty Intervals</h3>
                                    <div className="space-y-3">
                                        <div className="flex justify-between border-b border-slate-50 pb-2">
                                            <span className="text-slate-500">95% Confidence</span>
                                            <span className="font-mono font-medium text-blue-600">± {results.intervals['95'].half_width.toFixed(6)}</span>
                                        </div>
                                        <div className="flex justify-between border-b border-slate-50 pb-2">
                                            <span className="text-slate-500">99% Confidence</span>
                                            <span className="font-mono font-medium">± {results.intervals['99'].half_width.toFixed(6)}</span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-slate-500">Lower / Upper (95%)</span>
                                            <div className="text-right">
                                                <span className="font-mono text-xs block text-slate-500">{results.intervals['95'].lower.toFixed(4)}</span>
                                                <span className="font-mono text-xs block text-slate-500">{results.intervals['95'].upper.toFixed(4)}</span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </>
                    )}
                </div>
            </div>

            <LoadCalculationModal
                isOpen={isLoadModalOpen}
                onClose={() => setIsLoadModalOpen(false)}
                onSelect={handleLoad}
                type="Monte Carlo"
            />
        </div>
    );
}
