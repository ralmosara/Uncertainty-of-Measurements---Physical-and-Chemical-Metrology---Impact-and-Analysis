import React, { useState, useEffect } from 'react';
import { AlertTriangle, CheckCircle, XCircle, Info } from 'lucide-react';

export default function TURCalculator() {
    const [uutTolerance, setUutTolerance] = useState(1.0);
    const [refUncertainty, setRefUncertainty] = useState(0.25);
    const [tur, setTur] = useState(0);
    const [compliance, setCompliance] = useState('pass'); // pass, warn, fail

    useEffect(() => {
        if (refUncertainty === 0) {
            setTur(0);
            setCompliance('fail');
            return;
        }

        // TUR = Tolerance / (2 * Uncertainty) usually, or Tolerance / Uncertainty depending on definition
        // Commonly: TUR = UUT_Tolerance / (2 * Ref_Std_Uncertainty_k2) if using expanded
        // Or simply: TUR = Tolerance / Expanded_Uncertainty_of_Standard

        // Assuming inputs are:
        // uutTolerance: Total tolerance span (or half-span? usually specified as ±X)
        // refUncertainty: Expanded Uncertainty (k=2) of the standard

        // Scenario: Tolerance is ±T. Span is 2T? No, usually TUR = T / U_std
        const calculatedTUR = uutTolerance / refUncertainty;
        setTur(calculatedTUR);

        if (calculatedTUR >= 4.0) {
            setCompliance('pass');
        } else if (calculatedTUR >= 1.0) {
            setCompliance('warn');
        } else {
            setCompliance('fail');
        }
    }, [uutTolerance, refUncertainty]);

    return (
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden max-w-2xl">
            <div className="p-6 border-b border-slate-100">
                <h2 className="text-lg font-semibold text-slate-800">TUR Calculator</h2>
                <p className="text-sm text-slate-500">Test Uncertainty Ratio & Risk Analysis</p>
            </div>

            <div className="p-6 space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-2">
                        <label className="text-sm font-medium text-slate-700">UUT Tolerance (±)</label>
                        <div className="relative">
                            <input
                                type="number"
                                step="any"
                                value={uutTolerance}
                                onChange={(e) => setUutTolerance(parseFloat(e.target.value) || 0)}
                                className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 outline-none"
                            />
                        </div>
                        <p className="text-xs text-slate-500">Unit Under Test specification limits</p>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-medium text-slate-700">Reference Std. Uncertainty (k=2)</label>
                        <div className="relative">
                            <input
                                type="number"
                                step="any"
                                value={refUncertainty}
                                onChange={(e) => setRefUncertainty(parseFloat(e.target.value) || 0)}
                                className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 outline-none"
                            />
                        </div>
                        <p className="text-xs text-slate-500">Expanded uncertainty of the calibrator</p>
                    </div>
                </div>

                <div className="bg-slate-50 rounded-lg p-6 border border-slate-100 flex items-center justify-between">
                    <div>
                        <span className="text-sm text-slate-500 font-medium uppercase tracking-wider">Calculated TUR</span>
                        <div className="text-4xl font-bold text-slate-800 mt-1">
                            {tur.toFixed(2)}:1
                        </div>
                    </div>

                    <div className={`flex items-center space-x-2 px-4 py-2 rounded-full border ${compliance === 'pass' ? 'bg-emerald-50 border-emerald-200 text-emerald-700' :
                            compliance === 'warn' ? 'bg-amber-50 border-amber-200 text-amber-700' :
                                'bg-red-50 border-red-200 text-red-700'
                        }`}>
                        {compliance === 'pass' && <CheckCircle size={20} />}
                        {compliance === 'warn' && <AlertTriangle size={20} />}
                        {compliance === 'fail' && <XCircle size={20} />}

                        <span className="font-semibold uppercase text-sm">
                            {compliance === 'pass' ? 'Acceptable' :
                                compliance === 'warn' ? 'Risk High' : 'Fail'}
                        </span>
                    </div>
                </div>

                <div className="text-sm text-slate-600 bg-blue-50 p-4 rounded-lg flex items-start space-x-3">
                    <Info className="text-blue-500 shrink-0 mt-0.5" size={18} />
                    <div>
                        <p className="font-medium text-blue-900 mb-1">Compliance Rule (4:1)</p>
                        <p>
                            Industry standard suggests a TUR of 4:1 or greater to ensure measurement reliability.
                            {tur < 4 && tur >= 1 && " Your ratio is below 4:1, indicating higher risk of False Accept/Reject."}
                            {tur < 1 && " Your uncertainty exceeds the tolerance! Cannot verify compliance."}
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
