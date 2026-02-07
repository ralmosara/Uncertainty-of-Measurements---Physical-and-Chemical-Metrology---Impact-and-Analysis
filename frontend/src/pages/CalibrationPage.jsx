import React from 'react';
import TURCalculator from '../components/uncertainty/TURCalculator';

export default function CalibrationPage() {
    return (
        <div className="space-y-6">
            <div className="flex flex-col space-y-2">
                <h1 className="text-2xl font-bold text-gray-900">Calibration & TUR Analysis</h1>
                <p className="text-gray-500">
                    Analyze Test Uncertainty Ratios and assess measurement decision risks.
                </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <div className="space-y-6">
                    <TURCalculator />

                    {/* Placeholder for future Risk Analysis Chart */}
                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 min-h-[300px] flex items-center justify-center text-slate-400">
                        <p>Risk Analysis Visualization (Coming Soon)</p>
                    </div>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                    <h3 className="font-semibold text-slate-800 mb-4">Decision Rules Guide</h3>
                    <ul className="space-y-4 text-sm text-slate-600">
                        <li className="flex gap-3">
                            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 mt-2 shrink-0"></div>
                            <div>
                                <strong className="text-slate-900 block">Simple Acceptance</strong>
                                Accept if measuring result is within tolerance limits. Requires TUR ≥ 4:1.
                            </div>
                        </li>
                        <li className="flex gap-3">
                            <div className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-2 shrink-0"></div>
                            <div>
                                <strong className="text-slate-900 block">Guarded Acceptance</strong>
                                Accept if measuring result is within (Tolerance - Uncertainty). Used when TUR {'<'} 4:1.
                            </div>
                        </li>
                    </ul>
                </div>
            </div>
        </div>
    );
}
