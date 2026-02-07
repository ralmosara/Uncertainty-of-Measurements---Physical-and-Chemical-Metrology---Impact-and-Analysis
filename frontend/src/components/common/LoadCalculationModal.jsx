import React, { useState, useEffect } from 'react';
import { X, Calendar, FileText, Search, Loader } from 'lucide-react';
import { uncertaintyService } from '../../services/uncertaintyService';

export default function LoadCalculationModal({ isOpen, onClose, onSelect, type = 'GUM' }) {
    const [calculations, setCalculations] = useState([]);
    const [loading, setLoading] = useState(false);
    const [search, setSearch] = useState('');
    const [page, setPage] = useState(1);
    const [totalPages, setTotalPages] = useState(1);

    useEffect(() => {
        if (isOpen) {
            fetchCalculations(1);
        }
    }, [isOpen]);

    const fetchCalculations = async (pageNum) => {
        setLoading(true);
        try {
            const response = await uncertaintyService.getCalculations(pageNum);
            // Filter client-side for now if backend doesn't support type filtering on list endpoint
            // Assuming getCalculations returns all types. 
            // ideally backend should support filtering. 
            // For now let's just show all or filter if we can distinguish.
            // The API response for list might normally include method.

            let calcs = response.data.calculations;
            if (type === 'GUM') {
                calcs = calcs.filter(c => c.method !== 'Monte Carlo');
            } else if (type === 'Monte Carlo') {
                calcs = calcs.filter(c => c.method === 'Monte Carlo');
            }

            setCalculations(calcs);
            setTotalPages(response.data.pages);
            setPage(response.data.current_page);
        } catch (error) {
            console.error("Failed to load calculations", error);
        } finally {
            setLoading(false);
        }
    };

    const handleSelect = async (id) => {
        setLoading(true);
        try {
            const response = await uncertaintyService.getCalculation(id);
            onSelect(response.data);
            onClose();
        } catch (error) {
            console.error("Failed to load calculation details", error);
        } finally {
            setLoading(false);
        }
    };

    if (!isOpen) return null;

    const filteredCalculations = calculations.filter(c =>
        c.name.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-xl shadow-xl w-full max-w-2xl max-h-[80vh] flex flex-col">
                <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                    <h2 className="text-xl font-semibold text-slate-800">Load {type} Calculation</h2>
                    <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
                        <X size={24} />
                    </button>
                </div>

                <div className="p-4 border-b border-slate-100 bg-slate-50">
                    <div className="relative">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
                        <input
                            type="text"
                            placeholder="Search by name..."
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                            className="w-full pl-10 pr-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto p-4 space-y-2">
                    {loading && calculations.length === 0 ? (
                        <div className="flex justify-center items-center py-12">
                            <Loader className="animate-spin text-blue-600" size={32} />
                        </div>
                    ) : filteredCalculations.length === 0 ? (
                        <div className="text-center py-12 text-slate-400">
                            <FileText size={48} className="mx-auto mb-4 opacity-50" />
                            <p>No calculations found.</p>
                        </div>
                    ) : (
                        filteredCalculations.map(calc => (
                            <button
                                key={calc.id}
                                onClick={() => handleSelect(calc.id)}
                                className="w-full text-left p-4 rounded-lg hover:bg-slate-50 border border-transparent hover:border-slate-200 transition-all group"
                            >
                                <div className="flex justify-between items-start">
                                    <div>
                                        <h3 className="font-medium text-slate-800 group-hover:text-blue-600 transition-colors">
                                            {calc.name} ({calc.method || 'GUM'})
                                        </h3>
                                        <div className="flex items-center space-x-4 mt-1 text-sm text-slate-500">
                                            <span className="flex items-center">
                                                <Calendar size={14} className="mr-1" />
                                                {new Date(calc.created_at).toLocaleDateString()}
                                            </span>
                                            {calc.expanded_uncertainty && (
                                                <span>
                                                    U = {calc.expanded_uncertainty.toExponential(2)}
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                    <div className="text-xs font-semibold text-blue-600 bg-blue-50 px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity">
                                        Select
                                    </div>
                                </div>
                            </button>
                        ))
                    )}
                </div>

                <div className="p-4 border-t border-slate-100 bg-slate-50 flex justify-between items-center text-sm text-slate-500">
                    <span>Showing {filteredCalculations.length} results</span>
                    {/* Pagination could be added here if needed */}
                </div>
            </div>
        </div>
    );
}
