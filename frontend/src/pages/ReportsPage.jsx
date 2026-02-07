import React, { useState, useEffect, useCallback } from 'react';
import { FileText, Download, Trash2, RefreshCw, FileSpreadsheet, Filter, X, Calendar } from 'lucide-react';
import { reportService } from '../services/reportService';
import { uncertaintyService } from '../services/uncertaintyService';

export default function ReportsPage() {
    const [activeTab, setActiveTab] = useState('list'); // 'list' or 'generate'
    const [reports, setReports] = useState([]);
    const [calculations, setCalculations] = useState([]);
    const [loading, setLoading] = useState(false);

    // Filter State
    const [filterType, setFilterType] = useState('');
    const [startDate, setStartDate] = useState('');
    const [endDate, setEndDate] = useState('');

    // Generation Form State
    const [selectedCalcId, setSelectedCalcId] = useState('');
    const [reportType, setReportType] = useState('uncertainty_budget');
    const [format, setFormat] = useState('pdf');
    const [filename, setFilename] = useState('');
    const [generating, setGenerating] = useState(false);
    const [message, setMessage] = useState({ type: '', text: '' });

    const fetchReports = useCallback(async () => {
        setLoading(true);
        try {
            const filters = {};
            if (filterType) filters.type = filterType;
            if (startDate) filters.startDate = startDate;
            if (endDate) filters.endDate = endDate;
            const response = await reportService.getReports(1, filters);
            setReports(response.data.reports);
        } catch (error) {
            console.error("Failed to fetch reports", error);
        } finally {
            setLoading(false);
        }
    }, [filterType, startDate, endDate]);

    useEffect(() => {
        if (activeTab === 'list') {
            fetchReports();
        } else {
            fetchCalculations();
        }
    }, [activeTab, fetchReports]);

    const clearFilters = () => {
        setFilterType('');
        setStartDate('');
        setEndDate('');
    };

    const hasActiveFilters = filterType || startDate || endDate;

    const fetchCalculations = async () => {
        try {
            const response = await uncertaintyService.getCalculations(1);
            setCalculations(response.data.calculations);
        } catch (error) {
            console.error("Failed to fetch calculations", error);
        }
    };

    const handleGenerate = async (e) => {
        e.preventDefault();
        if (!selectedCalcId) {
            setMessage({ type: 'error', text: 'Please select a calculation.' });
            return;
        }

        setGenerating(true);
        setMessage({ type: '', text: '' });

        try {
            if (reportType === 'uncertainty_budget') {
                await reportService.generateUncertaintyBudget(selectedCalcId, format, filename);
            } else if (reportType === 'monte_carlo') {
                await reportService.generateMonteCarloReport(selectedCalcId, filename);
            }

            setMessage({ type: 'success', text: 'Report generated successfully!' });
            setActiveTab('list');
        } catch (error) {
            console.error(error);
            setMessage({ type: 'error', text: 'Failed to generate report.' });
        } finally {
            setGenerating(false);
        }
    };

    const handleDelete = async (id) => {
        if (!window.confirm('Are you sure you want to delete this report?')) return;
        try {
            await reportService.deleteReport(id);
            setReports(reports.filter(r => r.id !== id));
        } catch (error) {
            console.error("Failed to delete report", error);
        }
    };

    const formatDateTime = (dateStr) => {
        if (!dateStr) return 'N/A';
        const date = new Date(dateStr);
        return date.toLocaleString(undefined, {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    return (
        <div className="space-y-6">
            <div className="flex flex-col space-y-2">
                <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
                <p className="text-gray-500">
                    Generate and manage PDF/Excel reports for your uncertainty budgets and simulations.
                </p>
            </div>

            <div className="flex space-x-1 bg-slate-100 p-1 rounded-lg w-fit">
                <button
                    onClick={() => setActiveTab('list')}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${activeTab === 'list' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-600 hover:text-slate-800'
                        }`}
                >
                    Generated Reports
                </button>
                <button
                    onClick={() => setActiveTab('generate')}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${activeTab === 'generate' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-600 hover:text-slate-800'
                        }`}
                >
                    Generate New
                </button>
            </div>

            {activeTab === 'list' && (
                <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
                    <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                        <h2 className="font-semibold text-slate-800">Available Reports</h2>
                        <button onClick={fetchReports} className="text-slate-400 hover:text-blue-600 transition-colors">
                            <RefreshCw size={18} className={loading ? "animate-spin" : ""} />
                        </button>
                    </div>

                    {/* Filters */}
                    <div className="px-6 py-4 border-b border-slate-100 bg-slate-50/50">
                        <div className="flex items-center gap-4 flex-wrap">
                            <div className="flex items-center gap-2 text-sm text-slate-600">
                                <Filter size={16} />
                                <span className="font-medium">Filters:</span>
                            </div>

                            <select
                                value={filterType}
                                onChange={(e) => setFilterType(e.target.value)}
                                className="bg-white border border-slate-200 rounded-lg px-3 py-1.5 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                <option value="">All Types</option>
                                <option value="uncertainty_budget">Uncertainty Budget</option>
                                <option value="monte_carlo">Monte Carlo</option>
                                <option value="calibration_certificate">Calibration Certificate</option>
                            </select>

                            <div className="flex items-center gap-2">
                                <Calendar size={16} className="text-slate-400" />
                                <input
                                    type="date"
                                    value={startDate}
                                    onChange={(e) => setStartDate(e.target.value)}
                                    className="bg-white border border-slate-200 rounded-lg px-3 py-1.5 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                                    placeholder="Start date"
                                />
                                <span className="text-slate-400 text-sm">to</span>
                                <input
                                    type="date"
                                    value={endDate}
                                    onChange={(e) => setEndDate(e.target.value)}
                                    className="bg-white border border-slate-200 rounded-lg px-3 py-1.5 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                                    placeholder="End date"
                                />
                            </div>

                            {hasActiveFilters && (
                                <button
                                    onClick={clearFilters}
                                    className="flex items-center gap-1 text-sm text-slate-500 hover:text-red-600 transition-colors"
                                >
                                    <X size={14} />
                                    Clear
                                </button>
                            )}
                        </div>
                    </div>

                    {reports.length === 0 && !loading ? (
                        <div className="p-12 text-center text-slate-400">
                            <FileText size={48} className="mx-auto mb-4 opacity-50" />
                            <p>{hasActiveFilters ? 'No reports match the current filters.' : 'No reports generated yet.'}</p>
                        </div>
                    ) : (
                        <div className="overflow-x-auto">
                            <table className="w-full text-sm text-left">
                                <thead className="bg-slate-50 text-slate-600 font-medium border-b border-slate-200">
                                    <tr>
                                        <th className="px-6 py-3">Report Title</th>
                                        <th className="px-6 py-3">Type</th>
                                        <th className="px-6 py-3">Format</th>
                                        <th className="px-6 py-3">Generated</th>
                                        <th className="px-6 py-3 text-right">Actions</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-slate-100">
                                    {reports.map((report) => (
                                        <tr key={report.id} className="hover:bg-slate-50 transition-colors">
                                            <td className="px-6 py-4 font-medium text-slate-800">{report.title}</td>
                                            <td className="px-6 py-4 capitalize">{report.report_type.replace(/_/g, ' ')}</td>
                                            <td className="px-6 py-4 uppercase text-xs font-bold text-slate-500">
                                                <span className={`px-2 py-1 rounded ${report.file_format === 'pdf' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                                                    }`}>
                                                    {report.file_format}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 text-slate-500">
                                                {formatDateTime(report.generated_at)}
                                            </td>
                                            <td className="px-6 py-4 text-right space-x-2">
                                                <a
                                                    href={`/api/v1/reports/${report.id}/download`}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    className="inline-flex items-center text-blue-600 hover:text-blue-800"
                                                    title="Download"
                                                >
                                                    <Download size={18} />
                                                </a>
                                                <button
                                                    onClick={() => handleDelete(report.id)}
                                                    className="text-slate-400 hover:text-red-600"
                                                    title="Delete"
                                                >
                                                    <Trash2 size={18} />
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            )}

            {activeTab === 'generate' && (
                <div className="max-w-2xl mx-auto bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
                    <div className="p-6 border-b border-slate-100">
                        <h2 className="font-semibold text-slate-800">Generate New Report</h2>
                    </div>

                    <form onSubmit={handleGenerate} className="p-6 space-y-6">
                        {message.text && (
                            <div className={`p-4 rounded-lg ${message.type === 'error' ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'
                                }`}>
                                {message.text}
                            </div>
                        )}

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Report Type</label>
                            <select
                                value={reportType}
                                onChange={(e) => setReportType(e.target.value)}
                                className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                <option value="uncertainty_budget">Uncertainty Budget</option>
                                <option value="monte_carlo">Monte Carlo Simulation</option>
                            </select>
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Select Calculation Source</label>
                            <select
                                value={selectedCalcId}
                                onChange={(e) => setSelectedCalcId(e.target.value)}
                                className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-blue-500"
                                required
                            >
                                <option value="">-- Select Saved Calculation --</option>
                                {calculations.map(calc => (
                                    <option key={calc.id} value={calc.id}>
                                        {calc.name} ({formatDateTime(calc.created_at)})
                                    </option>
                                ))}
                            </select>
                            {calculations.length === 0 && (
                                <p className="text-xs text-amber-600">No saved calculations found. Please save a calculation first.</p>
                            )}
                        </div>

                        <div className="grid grid-cols-2 gap-6">
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">Filename (Optional)</label>
                                <input
                                    type="text"
                                    value={filename}
                                    onChange={(e) => setFilename(e.target.value)}
                                    placeholder="e.g. calibration-2023-001"
                                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-blue-500"
                                />
                            </div>

                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">Format</label>
                                <div className="flex space-x-4 pt-2">
                                    <label className="flex items-center space-x-2 cursor-pointer">
                                        <input
                                            type="radio"
                                            name="format"
                                            value="pdf"
                                            checked={format === 'pdf'}
                                            onChange={(e) => setFormat(e.target.value)}
                                            className="text-blue-600 focus:ring-blue-500"
                                        />
                                        <span className="text-sm text-slate-700 flex items-center"><FileText size={16} className="mr-1" /> PDF</span>
                                    </label>

                                    {reportType === 'uncertainty_budget' && (
                                        <label className="flex items-center space-x-2 cursor-pointer">
                                            <input
                                                type="radio"
                                                name="format"
                                                value="xlsx"
                                                checked={format === 'xlsx'}
                                                onChange={(e) => setFormat(e.target.value)}
                                                className="text-blue-600 focus:ring-blue-500"
                                            />
                                            <span className="text-sm text-slate-700 flex items-center"><FileSpreadsheet size={16} className="mr-1" /> Excel</span>
                                        </label>
                                    )}
                                </div>
                            </div>
                        </div>

                        <div className="pt-4">
                            <button
                                type="submit"
                                disabled={generating || !selectedCalcId}
                                className={`w-full py-3 rounded-lg text-white font-medium transition-all ${generating || !selectedCalcId
                                        ? 'bg-blue-300 cursor-not-allowed'
                                        : 'bg-blue-600 hover:bg-blue-700 shadow-md transform hover:-translate-y-0.5'
                                    }`}
                            >
                                {generating ? 'Generating...' : 'Generate Report'}
                            </button>
                        </div>
                    </form>
                </div>
            )}
        </div>
    );
}
