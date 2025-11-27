import React, { useState, useEffect, useMemo } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Alert, AlertDescription } from './ui/alert';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts';
import { resultsAPI, patientsAPI, remindersAPI, User, Patient, CTScan, HighRiskPatient } from '../services/api';
import { RemindersSection } from './RemindersSection';
import { 
  Users, 
  UserCheck,
  FileText,
  Activity,
  TrendingUp,
  Loader2, 
  AlertCircle, 
  Shield,
  Database,
  RefreshCw,
  Eye,
  Bell,
  Mail,
  Phone
} from 'lucide-react';

interface AdminDashboardPageProps {
  onNavigate: (page: string) => void;
}

export function AdminDashboardPage({ onNavigate }: AdminDashboardPageProps) {
  const [allScans, setAllScans] = useState<CTScan[]>([]);
  const [allPatients, setAllPatients] = useState<Patient[]>([]);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState<'overview' | 'users' | 'patients' | 'scans' | 'reminders'>('overview');
  const [highRiskPatients, setHighRiskPatients] = useState<any[]>([]);
  const [isLoadingHighRisk, setIsLoadingHighRisk] = useState(false);

  useEffect(() => {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
      try {
        const userData = JSON.parse(savedUser);
        setCurrentUser(userData);
        if (!userData.is_admin) {
          onNavigate('home');
        }
      } catch (err) {
        console.error('Failed to parse user data:', err);
      }
    }
  }, [onNavigate]);

  // Refresh data when component mounts or when navigating to this page
  useEffect(() => {
    fetchAllData();
  }, []);

  const fetchAllData = async () => {
    try {
      setIsLoading(true);
      setError('');

      // Fetch all patients (admins can see all)
      const patients = await patientsAPI.getAll();
      setAllPatients(patients);

      // Fetch all scans (we'll need to get scans for all patients)
      // For now, we'll use the results API which shows user's scans
      // Note: This might need a backend admin endpoint to fetch all scans
      try {
        const userScans = await resultsAPI.getUserScans(0, 1000);
        setAllScans(userScans);
      } catch (err) {
        console.warn('Failed to fetch scans:', err);
      }

    } catch (err: any) {
      setError(err.message || 'Failed to load admin dashboard data.');
    } finally {
      setIsLoading(false);
    }
  };

  // Calculate system-wide statistics
  const systemStats = useMemo(() => {
    const totalPatients = allPatients.length;
    const totalScans = allScans.length;
    const completedScans = allScans.filter(s => s.prediction).length;
    const positiveScans = allScans.filter(s => {
      const pred = (s.prediction || '').toLowerCase();
      return pred !== 'normal' && pred !== 'benign' && pred !== '';
    }).length;
    const normalScans = allScans.filter(s => {
      const pred = (s.prediction || '').toLowerCase();
      return pred === 'normal' || pred === 'benign';
    }).length;

    // Patient statistics
    const patientsWithScans = new Set(allScans.map(s => s.patient_id)).size;
    const highRiskPatients = allPatients.filter(p => 
      (p.age && p.age >= 55) ||
      (p.smoking_status && p.smoking_status !== 'never') ||
      p.family_history_lung_cancer
    ).length;

    const avgConfidence = allScans.length > 0
      ? allScans
          .filter(s => s.confidence !== null && s.confidence !== undefined)
          .reduce((sum, s) => sum + (s.confidence || 0), 0) / 
          allScans.filter(s => s.confidence !== null && s.confidence !== undefined).length
      : 0;

    return {
      totalPatients,
      totalScans,
      completedScans,
      positiveScans,
      normalScans,
      patientsWithScans,
      highRiskPatients,
      avgConfidence: avgConfidence * 100
    };
  }, [allPatients, allScans]);

  // Prepare chart data
  const chartData = useMemo(() => {
    // Classification distribution
    const classificationCount: Record<string, number> = {};
    allScans.forEach(scan => {
      const pred = scan.prediction || 'Pending';
      classificationCount[pred] = (classificationCount[pred] || 0) + 1;
    });

    // Gender distribution
    const genderCount: Record<string, number> = {};
    allPatients.forEach(p => {
      const gender = p.gender || 'Unknown';
      genderCount[gender] = (genderCount[gender] || 0) + 1;
    });

    // Smoking status distribution
    const smokingCount: Record<string, number> = {};
    allPatients.forEach(p => {
      const status = p.smoking_status || 'Unknown';
      smokingCount[status] = (smokingCount[status] || 0) + 1;
    });

    // Scan volume over time (last 7 days)
    const now = new Date();
    const last7Days = Array.from({ length: 7 }, (_, i) => {
      const date = new Date(now);
      date.setDate(date.getDate() - (6 - i));
      return date.toISOString().split('T')[0];
    });

    const scanVolume = last7Days.map(date => {
      const count = allScans.filter(s => {
        const uploadDate = new Date(s.upload_time).toISOString().split('T')[0];
        return uploadDate === date;
      }).length;
      return { date: date.split('-')[2], count };
    });

    return {
      classification: Object.entries(classificationCount).map(([name, value]) => ({ name, value })),
      gender: Object.entries(genderCount).map(([name, value]) => ({ name, value })),
      smoking: Object.entries(smokingCount).map(([name, value]) => ({ name, value })),
      scanVolume
    };
  }, [allScans, allPatients]);

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
          <p className="text-slate-600">Loading admin dashboard...</p>
        </div>
      </div>
    );
  }

  if (!currentUser?.is_admin) {
    return (
      <div className="max-w-7xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <AlertCircle className="w-16 h-16 text-amber-600 mx-auto" />
          <h2 className="text-2xl font-bold text-slate-900">Access Restricted</h2>
          <p className="text-slate-600">
            Admin dashboard is only available to administrators.
          </p>
          <Button onClick={() => onNavigate('home')} className="bg-blue-600 hover:bg-blue-700">
            Return to Home
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900 flex items-center space-x-3">
            <Shield className="w-8 h-8 text-blue-600" />
            <span>Admin Dashboard</span>
          </h1>
          <p className="text-lg text-slate-600 mt-2">
            System-wide overview, user management, and analytics
          </p>
        </div>
          <Button 
            variant="outline" 
          onClick={fetchAllData}
            disabled={isLoading}
          >
            <RefreshCw className={`w-4 h-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
      </div>

                {error && (
                  <Alert variant="destructive">
                    <AlertCircle className="h-4 w-4" />
                    <AlertDescription>{error}</AlertDescription>
                  </Alert>
                )}

      {/* Tabs */}
      <div className="border-b border-slate-200">
        <nav className="flex space-x-8">
          {[
            { id: 'overview', label: 'Overview' },
            { id: 'patients', label: 'Patients' },
            { id: 'scans', label: 'Scans' },
            { id: 'reminders', label: 'Reminders' }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab.id
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
                  </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <>
      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Total Patients</p>
                    <p className="text-2xl font-bold text-slate-900">{systemStats.totalPatients}</p>
              </div>
              <Users className="h-8 w-8 text-blue-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                    <p className="text-sm font-medium text-slate-600">Total Scans</p>
                    <p className="text-2xl font-bold text-slate-900">{systemStats.totalScans}</p>
              </div>
                  <FileText className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                    <p className="text-sm font-medium text-slate-600">Positive Cases</p>
                    <p className="text-2xl font-bold text-slate-900">{systemStats.positiveScans}</p>
              </div>
                  <Activity className="h-8 w-8 text-red-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                    <p className="text-sm font-medium text-slate-600">High Risk Patients</p>
                    <p className="text-2xl font-bold text-slate-900">{systemStats.highRiskPatients}</p>
              </div>
                  <AlertCircle className="h-8 w-8 text-yellow-600" />
            </div>
          </CardContent>
        </Card>
      </div>

          {/* Charts */}
          {systemStats.totalScans > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {chartData.classification.length > 0 && (
          <Card>
            <CardHeader>
                    <CardTitle>Classification Distribution</CardTitle>
            </CardHeader>
            <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                          data={chartData.classification}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                          {chartData.classification.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={['#3b82f6', '#10b981', '#ef4444', '#f59e0b', '#8b5cf6'][index % 5]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
            </CardContent>
          </Card>
              )}
              {chartData.scanVolume.length > 0 && (
          <Card>
            <CardHeader>
                    <CardTitle>Scan Volume (Last 7 Days)</CardTitle>
            </CardHeader>
            <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={chartData.scanVolume}>
                    <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                        <Line type="monotone" dataKey="count" stroke="#3b82f6" strokeWidth={2} />
                      </LineChart>
                </ResponsiveContainer>
            </CardContent>
          </Card>
              )}
            </div>
          )}

          {systemStats.totalPatients > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {chartData.gender.length > 0 && (
          <Card>
            <CardHeader>
                    <CardTitle>Gender Distribution</CardTitle>
            </CardHeader>
            <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={chartData.gender}>
                    <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                        <Bar dataKey="value" fill="#8b5cf6" />
                  </BarChart>
                </ResponsiveContainer>
            </CardContent>
          </Card>
              )}
              {chartData.smoking.length > 0 && (
                <Card>
              <CardHeader>
                    <CardTitle>Smoking Status Distribution</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={chartData.smoking}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                        <Bar dataKey="value" fill="#10b981" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          )}
        </div>
          )}
        </>
      )}

      {/* Patients Tab */}
      {activeTab === 'patients' && (
      <Card>
        <CardHeader>
            <CardTitle>All Patients ({systemStats.totalPatients})</CardTitle>
        </CardHeader>
        <CardContent>
            {allPatients.length === 0 ? (
            <div className="text-center py-12">
              <Users className="w-12 h-12 text-slate-400 mx-auto mb-4" />
                <p className="text-slate-600">No patients found.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Name</TableHead>
                    <TableHead>Age</TableHead>
                    <TableHead>Gender</TableHead>
                    <TableHead>Contact</TableHead>
                    <TableHead>Risk Factors</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                    {allPatients.map((patient) => (
                    <TableRow key={patient.id}>
                      <TableCell className="font-medium">{patient.name}</TableCell>
                      <TableCell>{patient.age || 'N/A'}</TableCell>
                      <TableCell>{patient.gender || 'N/A'}</TableCell>
                      <TableCell>
                        <div className="space-y-1">
                          {patient.email && (
                              <div className="text-sm text-slate-600">{patient.email}</div>
                          )}
                          {patient.phone && (
                              <div className="text-sm text-slate-600">{patient.phone}</div>
                          )}
                            {!patient.email && !patient.phone && (
                              <span className="text-slate-400 text-sm">No contact</span>
                            )}
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex flex-wrap gap-1">
                          {patient.age && patient.age >= 55 && (
                            <Badge variant="outline" className="text-xs">Age</Badge>
                          )}
                            {patient.smoking_status && patient.smoking_status !== 'never' && (
                            <Badge variant="outline" className="text-xs">Smoking</Badge>
                          )}
                          {patient.family_history_lung_cancer && (
                            <Badge variant="outline" className="text-xs">Family History</Badge>
                          )}
                        </div>
                      </TableCell>
                      <TableCell>
                              <Button
                                size="sm"
                                variant="outline"
                            onClick={() => onNavigate('patients')}
                                className="text-blue-600 hover:text-blue-700"
                              >
                            <Eye className="w-4 h-4 mr-2" />
                            View
                              </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
      )}

      {/* Scans Tab */}
      {activeTab === 'scans' && (
        <Card>
          <CardHeader>
            <CardTitle>All Scans ({systemStats.totalScans})</CardTitle>
          </CardHeader>
          <CardContent>
            {allScans.length === 0 ? (
              <div className="text-center py-12">
                <FileText className="w-12 h-12 text-slate-400 mx-auto mb-4" />
                <p className="text-slate-600">No scans found.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Scan ID</TableHead>
                      <TableHead>Filename</TableHead>
                      <TableHead>Prediction</TableHead>
                      <TableHead>Confidence</TableHead>
                      <TableHead>Model</TableHead>
                      <TableHead>Upload Time</TableHead>
                      <TableHead>Actions</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {allScans.map((scan) => (
                      <TableRow key={scan.id}>
                        <TableCell className="font-medium">#{scan.id}</TableCell>
                        <TableCell className="max-w-xs truncate">{scan.filename}</TableCell>
                        <TableCell>
                          {scan.prediction ? (
                            <Badge 
                              variant={scan.prediction.toLowerCase() === 'normal' ? 'default' : 'destructive'}
                            >
                              {scan.prediction}
                            </Badge>
                          ) : (
                            <Badge variant="outline">Pending</Badge>
                          )}
                        </TableCell>
                        <TableCell>
                          {scan.confidence 
                            ? `${(scan.confidence * 100).toFixed(1)}%` 
                            : 'N/A'}
                        </TableCell>
                        <TableCell className="text-sm text-slate-600">
                          {scan.model_used || 'N/A'}
                        </TableCell>
                        <TableCell className="text-sm text-slate-600">
                          {new Date(scan.upload_time).toLocaleDateString()}
                        </TableCell>
                        <TableCell>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => onNavigate('results')}
                            className="text-blue-600 hover:text-blue-700"
                          >
                            <Eye className="w-4 h-4 mr-2" />
                            View
              </Button>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Reminders Tab */}
      {activeTab === 'reminders' && (
        <RemindersSection onNavigate={onNavigate} />
      )}
    </div>
  );
}

