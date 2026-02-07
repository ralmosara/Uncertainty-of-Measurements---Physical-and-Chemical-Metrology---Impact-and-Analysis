import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import AppLayout from './layouts/AppLayout';
import Dashboard from './pages/Dashboard';
import UncertaintyCalculator from './pages/UncertaintyCalculator';
import CalibrationPage from './pages/CalibrationPage';
import MonteCarloPage from './pages/MonteCarloPage';
import ReportsPage from './pages/ReportsPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<AppLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="calculator" element={<UncertaintyCalculator />} />
          <Route path="calibration" element={<CalibrationPage />} />
          <Route path="monte-carlo" element={<MonteCarloPage />} />
          <Route path="reports" element={<ReportsPage />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
