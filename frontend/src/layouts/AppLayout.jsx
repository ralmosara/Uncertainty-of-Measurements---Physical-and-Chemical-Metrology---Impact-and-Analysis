import { Outlet, Link, useLocation } from 'react-router-dom';
import { Home, Calculator, BarChart2, Activity, FileText } from 'lucide-react';
import clsx from 'clsx';

const NavItem = ({ to, icon: Icon, label }) => {
    const location = useLocation();
    const isActive = location.pathname === to || (to !== '/' && location.pathname.startsWith(to));

    return (
        <Link
            to={to}
            className={clsx(
                "flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors",
                isActive
                    ? "bg-blue-600 text-white"
                    : "text-slate-300 hover:bg-slate-800 hover:text-white"
            )}
        >
            <Icon size={20} />
            <span className="font-medium">{label}</span>
        </Link>
    );
};

export default function AppLayout() {
    return (
        <div className="flex h-screen bg-slate-50">
            {/* Sidebar */}
            <aside className="w-64 bg-slate-900 text-white flex flex-col">
                <div className="p-6 border-b border-slate-800">
                    <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-teal-400">
                        Metrology Lab
                    </h1>
                    <p className="text-xs text-slate-400 mt-1">Uncertainty Analysis</p>
                </div>

                <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
                    <NavItem to="/" icon={Home} label="Dashboard" />
                    <NavItem to="/calculator" icon={Calculator} label="Uncertainty Calc" />
                    <NavItem to="/calibration" icon={Activity} label="Calibration & TUR" />
                    <NavItem to="/monte-carlo" icon={BarChart2} label="Monte Carlo" />
                    <NavItem to="/reports" icon={FileText} label="Reports" />
                </nav>

                <div className="p-4 border-t border-slate-800 text-center">
                    <p className="text-xs text-slate-500">&copy; 2026 Metrology Sys</p>
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 overflow-auto">
                <header className="bg-white shadow-sm border-b border-gray-200 px-8 py-4">
                    <h2 className="text-lg font-semibold text-gray-800">
                        {/* Dynamic Header could go here */}
                        Metrology Application
                    </h2>
                </header>
                <div className="p-8">
                    <Outlet />
                </div>
            </main>
        </div>
    );
}
