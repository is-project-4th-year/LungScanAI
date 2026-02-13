import React, { useState, useEffect } from 'react';
import { Button } from './components/ui/button';
import { LandingPage } from './components/LandingPage';
import { UploadPage } from './components/UploadPage';
import { ResultsPage } from './components/ResultsPage';
import { ReportPage } from './components/ReportPage';
import { ClinicianDashboardPage } from './components/ClinicianDashboardPage';
import { AdminDashboardPage } from './components/AdminDashboardPage';
import { PatientsPage } from './components/PatientsPage';
import { AuthPage } from './components/AuthPage';
import { User, getAuthToken, removeAuthToken } from './services/api';
import { Stethoscope, Upload, BarChart3, FileText, Settings, LogOut, User as UserIcon, Users } from 'lucide-react';

type Page = 'home' | 'upload' | 'results' | 'reports' | 'dashboard' | 'patients';

export default function App() {
  const [currentPage, setCurrentPage] = useState<Page>('home');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing session on app load
  useEffect(() => {
    const token = getAuthToken();
    const savedUser = localStorage.getItem('currentUser');
    if (token && savedUser) {
      try {
        const userData = JSON.parse(savedUser);
        setCurrentUser(userData);
        setIsAuthenticated(true);
      } catch (error) {
        localStorage.removeItem('currentUser');
        removeAuthToken();
      }
    }
    setIsLoading(false);
  }, []);

  const handleLogin = (userData: User) => {
    setCurrentUser(userData);
    setIsAuthenticated(true);
    // Save session to localStorage
    localStorage.setItem('currentUser', JSON.stringify(userData));
  };

  const handleLogout = () => {
    setCurrentUser(null);
    setIsAuthenticated(false);
    setCurrentPage('home');
    localStorage.removeItem('currentUser');
    removeAuthToken();
  };

  // Navigation items - different for admin vs clinician
  const navigation = currentUser?.is_admin
    ? [
        { id: 'home', label: 'Home', icon: Stethoscope },
        { id: 'patients', label: 'Patients', icon: Users },
        { id: 'dashboard', label: 'Admin Dashboard', icon: Settings }
      ]
    : [
        { id: 'home', label: 'Home', icon: Stethoscope },
        { id: 'upload', label: 'Upload', icon: Upload },
        { id: 'results', label: 'Results', icon: BarChart3 },
        { id: 'reports', label: 'Reports', icon: FileText },
        { id: 'dashboard', label: 'Dashboard', icon: Settings }
      ];


  // Convert User to PatientData format for components that still expect it
  const currentPatient = currentUser ? {
    patientId: currentUser.id.toString(),
    firstName: currentUser.first_name,
    lastName: currentUser.last_name,
    email: currentUser.email,
    phone: currentUser.phone,
    dateOfBirth: '', // Not available in User model
  } : null;

  const renderPage = () => {
    try {
      switch (currentPage) {
        case 'home':
          return <LandingPage onNavigate={setCurrentPage} />;
        case 'patients':
          return <PatientsPage onNavigate={setCurrentPage} currentPatient={currentPatient} />;
        case 'upload':
          return <UploadPage onNavigate={setCurrentPage} currentPatient={currentPatient} />;
        case 'results':
          return <ResultsPage onNavigate={setCurrentPage} currentPatient={currentPatient} />;
        case 'reports':
          return <ReportPage onNavigate={setCurrentPage} currentPatient={currentPatient} />;
        case 'dashboard':
          // Show different dashboard based on user role
          if (currentUser?.is_admin) {
            return <AdminDashboardPage onNavigate={setCurrentPage} />;
          } else {
            return <ClinicianDashboardPage onNavigate={setCurrentPage} />;
          }
        default:
          return <LandingPage onNavigate={setCurrentPage} />;
      }
    } catch (error) {
      console.error('Error rendering page:', error);
      return (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h2 className="text-xl font-bold text-red-900 mb-2">Error Loading Page</h2>
            <p className="text-red-700">An error occurred while loading this page. Please try refreshing.</p>
          </div>
        </div>
      );
    }
  };

  // Show loading spinner while checking authentication
  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="text-center space-y-4">
          <div className="w-12 h-12 bg-blue-600 rounded-lg flex items-center justify-center mx-auto animate-pulse">
            <Stethoscope className="w-6 h-6 text-white" />
          </div>
          <p className="text-slate-600">Loading LungScan AI...</p>
        </div>
      </div>
    );
  }

  // Show authentication page if not logged in
  if (!isAuthenticated) {
    return <AuthPage onLogin={handleLogin} />;
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Navigation Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                <Stethoscope className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-semibold text-slate-900">LungScan AI</span>
            </div>

            {/* Navigation */}
            <nav className="hidden md:flex space-x-8">
              {navigation.map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.id}
                    onClick={() => setCurrentPage(item.id as Page)}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-md transition-colors ${
                      currentPage === item.id
                        ? 'text-blue-600 bg-blue-50'
                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>

            {/* User Info & Logout */}
            <div className="flex items-center space-x-4">
              <div className="hidden md:flex items-center space-x-3">
                <div className="text-right">
                  <p className="text-sm font-medium text-slate-900">
                    {currentUser?.first_name} {currentUser?.last_name}
                  </p>
                  <p className="text-xs text-slate-500">{currentUser?.username}</p>
                </div>
                <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <UserIcon className="w-4 h-4 text-blue-600" />
                </div>
              </div>
              <Button 
                variant="outline" 
                size="sm" 
                onClick={handleLogout}
                className="text-slate-600 hover:text-slate-900"
              >
                <LogOut className="w-4 h-4 mr-2" />
                <span className="hidden sm:inline">Logout</span>
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {renderPage()}
      </main>
    </div>
  );
}