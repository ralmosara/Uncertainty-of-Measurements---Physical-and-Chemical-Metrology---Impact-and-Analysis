import React from 'react';
import { ShieldCheck, AlertTriangle, FileText } from 'lucide-react';

const StatCard = ({ title, value, icon: Icon, color }) => (
    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center space-x-4">
        <div className={`p-3 rounded-lg ${color}`}>
            <Icon size={24} className="text-white" />
        </div>
        <div>
            <p className="text-sm text-gray-500 font-medium">{title}</p>
            <h3 className="text-2xl font-bold text-gray-900">{value}</h3>
        </div>
    </div>
);

export default function Dashboard() {
    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
                <p className="text-gray-500">Welcome to the Metrology Uncertainty Analysis System.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <StatCard
                    title="Active Calibrations"
                    value="12"
                    icon={ShieldCheck}
                    color="bg-blue-500"
                />
                <StatCard
                    title="Pending Reviews"
                    value="3"
                    icon={AlertTriangle}
                    color="bg-amber-500"
                />
                <StatCard
                    title="Reports Generated"
                    value="128"
                    icon={FileText}
                    color="bg-emerald-500"
                />
            </div>

            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                <h2 className="text-lg font-bold text-gray-900 mb-4">Recent Activity</h2>
                <div className="text-center py-12 text-gray-400">
                    <p>No recent activity data available.</p>
                </div>
            </div>
        </div>
    );
}
