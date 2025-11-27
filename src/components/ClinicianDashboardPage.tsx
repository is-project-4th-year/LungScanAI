import React, { useState, useEffect, useMemo } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Alert, AlertDescription } from './ui/alert';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line, AreaChart, Area } from 'recharts';
import { resultsAPI, metricsAPI, CTScan, Statistics, ModelComparison, ModelPerformance } from '../services/api';
import { 
  Brain, 
  Activity, 
  TrendingUp,
  Loader2, 
  AlertCircle, 
  CheckCircle,
  Calendar,
  RefreshCw,
  Upload,
  BarChart3,
  FileText
} from 'lucide-react';

interface ClinicianDashboardPageProps {
  onNavigate: (page: string) => void;
}

export function ClinicianDashboardPage({ onNavigate }: ClinicianDashboardPageProps) {
  const [scans, setScans] = useState<CTScan[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [statistics, setStatistics] = useState<Statistics | null>(null);
  const [modelComparison, setModelComparison] = useState<ModelComparison | null>(null);
  const [modelPerformance, setModelPerformance] = useState<ModelPerformance | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setIsLoading(true);
      setError('');
      
      // Fetch user's scans
      const userScans = await resultsAPI.getUserScans(0, 1000);
      setScans(userScans);

      // Fetch metrics
      try {
        const [stats, comparison, performance] = await Promise.all([
          metricsAPI.getStatistics(),
          metricsAPI.getModelComparison(),
          metricsAPI.getModelPerformance()
        ]);
        setStatistics(stats);
        setModelComparison(comparison);
        setModelPerformance(performance);
      } catch (err) {
        console.warn('Failed to fetch metrics:', err);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load dashboard data.');
    } finally {
      setIsLoading(false);
    }
  };

  // Calculate statistics from scans
  const scanStats = useMemo(() => {
    const totalScans = scans.length;
    const completedScans = scans.filter(s => s.prediction).length;
    const positiveScans = scans.filter(s => {
      const pred = (s.prediction || '').toLowerCase();
      return pred !== 'normal' && pred !== 'benign' && pred !== '';
    }).length;
    const normalScans = scans.filter(s => {
      const pred = (s.prediction || '').toLowerCase();
      return pred === 'normal' || pred === 'benign';
    }).length;

    const avgConfidence = scans.length > 0
      ? scans
          .filter(s => s.confidence !== null && s.confidence !== undefined)
          .reduce((sum, s) => sum + (s.confidence || 0), 0) / 
          scans.filter(s => s.confidence !== null && s.confidence !== undefined).length
      : 0;

    return {
      totalScans,
      completedScans,
      positiveScans,
      normalScans,
      avgConfidence: avgConfidence * 100
    };
  }, [scans]);

  // Prepare chart data
  const chartData = useMemo(() => {
    // Classification distribution
    const classificationCount: Record<string, number> = {};
    scans.forEach(scan => {
      if (scan.prediction) {
        const pred = scan.prediction.toLowerCase();
        classificationCount[pred] = (classificationCount[pred] || 0) + 1;
      }
    });
    const classificationData = Object.entries(classificationCount).map(([name, value]) => ({
      name: name.charAt(0).toUpperCase() + name.slice(1).replace(/\./g, ' '),
      value
    }));

    // Confidence distribution (grouped into ranges)
    const confidenceRanges = {
      '0-20%': 0,
      '21-40%': 0,
      '41-60%': 0,
      '61-80%': 0,
      '81-100%': 0
    };
    scans.forEach(scan => {
      if (scan.confidence !== null && scan.confidence !== undefined) {
        const conf = scan.confidence * 100;
        if (conf <= 20) confidenceRanges['0-20%']++;
        else if (conf <= 40) confidenceRanges['21-40%']++;
        else if (conf <= 60) confidenceRanges['41-60%']++;
        else if (conf <= 80) confidenceRanges['61-80%']++;
        else confidenceRanges['81-100%']++;
      }
    });
    const confidenceData = Object.entries(confidenceRanges).map(([name, value]) => ({ name, value }));

    // Scans over time (grouped by date)
    const scansByDate: Record<string, { date: string; total: number; positive: number; normal: number }> = {};
    scans.forEach(scan => {
      if (scan.upload_time) {
        const date = new Date(scan.upload_time).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        if (!scansByDate[date]) {
          scansByDate[date] = { date, total: 0, positive: 0, normal: 0 };
        }
        scansByDate[date].total++;
        const pred = (scan.prediction || '').toLowerCase();
        if (pred === 'normal' || pred === 'benign') {
          scansByDate[date].normal++;
        } else if (pred !== '') {
          scansByDate[date].positive++;
        }
      }
    });
    const timeSeriesData = Object.values(scansByDate)
      .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
      .slice(-30); // Last 30 days

    // Model usage distribution
    const modelUsage: Record<string, number> = {};
    scans.forEach(scan => {
      const model = scan.model_used || 'Unknown';
      modelUsage[model] = (modelUsage[model] || 0) + 1;
    });
    const modelData = Object.entries(modelUsage).map(([name, value]) => ({ name, value }));

    return {
      classification: classificationData,
      confidence: confidenceData,
      timeSeries: timeSeriesData,
      models: modelData
    };
  }, [scans]);

  // Get recent scans
  const recentScans = useMemo(() => {
    return scans
      .sort((a, b) => new Date(b.upload_time || '').getTime() - new Date(a.upload_time || '').getTime())
      .slice(0, 10)
      .map(scan => ({
        id: scan.id.toString(),
        date: scan.upload_time ? new Date(scan.upload_time).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : 'N/A',
        result: scan.prediction || 'Pending',
        confidence: scan.confidence ? (scan.confidence * 100).toFixed(1) : 'N/A',
        model: scan.model_used || 'Unknown',
        status: scan.prediction ? 'Completed' : 'Processing'
      }));
  }, [scans]);

  const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
          <p className="text-slate-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
            Clinician Dashboard
          </h1>
          <p className="text-lg text-slate-600 mt-2">
            CT scan analysis statistics and performance metrics
          </p>
        </div>
        <div className="flex space-x-3">
          <Button 
            variant="outline" 
            onClick={fetchData}
            disabled={isLoading}
          >
            <RefreshCw className={`w-4 h-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
          <Button 
            onClick={() => onNavigate('upload')}
            className="bg-blue-600 hover:bg-blue-700"
          >
            <Upload className="w-4 h-4 mr-2" />
            Upload Scan
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Total Scans</p>
                <p className="text-2xl font-bold text-slate-900">{scanStats.totalScans}</p>
              </div>
              <Activity className="h-8 w-8 text-blue-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Completed</p>
                <p className="text-2xl font-bold text-slate-900">{scanStats.completedScans}</p>
              </div>
              <CheckCircle className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Positive Cases</p>
                <p className="text-2xl font-bold text-slate-900">{scanStats.positiveScans}</p>
                <p className="text-xs text-slate-500 mt-1">
                  {scanStats.totalScans > 0 ? ((scanStats.positiveScans / scanStats.totalScans) * 100).toFixed(1) : '0'}% detection rate
                </p>
              </div>
              <AlertCircle className="h-8 w-8 text-red-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Avg Confidence</p>
                <p className="text-2xl font-bold text-slate-900">{scanStats.avgConfidence.toFixed(1)}%</p>
              </div>
              <Brain className="h-8 w-8 text-purple-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      {scans.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Classification Distribution */}
          <Card>
            <CardHeader>
              <CardTitle>Classification Distribution</CardTitle>
            </CardHeader>
            <CardContent>
              {chartData.classification.length > 0 ? (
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
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-center text-slate-500 py-8">No classification data available</p>
              )}
            </CardContent>
          </Card>

          {/* Confidence Distribution */}
          <Card>
            <CardHeader>
              <CardTitle>Confidence Distribution</CardTitle>
            </CardHeader>
            <CardContent>
              {chartData.confidence.filter(d => d.value > 0).length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={chartData.confidence}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="value" fill="#3b82f6" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-center text-slate-500 py-8">No confidence data available</p>
              )}
            </CardContent>
          </Card>

          {/* Scan Volume Over Time */}
          <Card>
            <CardHeader>
              <CardTitle>Scan Volume Over Time</CardTitle>
            </CardHeader>
            <CardContent>
              {chartData.timeSeries.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={chartData.timeSeries}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Area type="monotone" dataKey="total" stackId="1" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.6} name="Total Scans" />
                    <Area type="monotone" dataKey="positive" stackId="2" stroke="#ef4444" fill="#ef4444" fillOpacity={0.6} name="Positive Cases" />
                    <Area type="monotone" dataKey="normal" stackId="2" stroke="#10b981" fill="#10b981" fillOpacity={0.6} name="Normal Cases" />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-center text-slate-500 py-8">No time series data available</p>
              )}
            </CardContent>
          </Card>

          {/* Model Usage */}
          <Card>
            <CardHeader>
              <CardTitle>Model Usage</CardTitle>
            </CardHeader>
            <CardContent>
              {chartData.models.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={chartData.models}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="value" fill="#8b5cf6" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-center text-slate-500 py-8">No model data available</p>
              )}
            </CardContent>
          </Card>
        </div>
      )}

      {/* Recent Scans Table */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Recent Scans</CardTitle>
          <div className="flex space-x-2">
            <Button 
              variant="outline" 
              size="sm"
              onClick={() => onNavigate('results')}
            >
              <BarChart3 className="w-4 h-4 mr-2" />
              View All Results
            </Button>
            <Button 
              variant="outline" 
              size="sm"
              onClick={() => onNavigate('reports')}
            >
              <FileText className="w-4 h-4 mr-2" />
              View Reports
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {recentScans.length === 0 ? (
            <div className="text-center py-12">
              <Upload className="w-12 h-12 text-slate-400 mx-auto mb-4" />
              <p className="text-slate-600 mb-4">No scans found. Upload your first scan to get started.</p>
              <Button onClick={() => onNavigate('upload')} className="bg-blue-600 hover:bg-blue-700">
                <Upload className="w-4 h-4 mr-2" />
                Upload Scan
              </Button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Scan ID</TableHead>
                    <TableHead>Date</TableHead>
                    <TableHead>Result</TableHead>
                    <TableHead>Confidence</TableHead>
                    <TableHead>Model</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {recentScans.map((scan) => (
                    <TableRow key={scan.id}>
                      <TableCell className="font-medium">#{scan.id}</TableCell>
                      <TableCell>
                        <div className="flex items-center space-x-2">
                          <Calendar className="w-4 h-4 text-slate-400" />
                          <span>{scan.date}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <Badge variant={
                          (scan.result && 
                           scan.result.toLowerCase() !== 'normal' && 
                           scan.result !== 'Normal' && 
                           scan.result !== 'NORMAL' &&
                           scan.result.toLowerCase() !== 'benign' &&
                           scan.result !== 'Benign')
                            ? 'destructive' 
                            : 'secondary'
                        }>
                          {scan.result}
                        </Badge>
                      </TableCell>
                      <TableCell>{scan.confidence}%</TableCell>
                      <TableCell>{scan.model}</TableCell>
                      <TableCell>
                        <div className="flex items-center space-x-2">
                          {scan.status === 'Completed' ? (
                            <CheckCircle className="w-4 h-4 text-green-600" />
                          ) : (
                            <Loader2 className="w-4 h-4 text-amber-600 animate-spin" />
                          )}
                          <span className="text-sm">{scan.status}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <Button 
                          variant="outline" 
                          size="sm"
                          onClick={() => {
                            sessionStorage.setItem('lastScanId', scan.id);
                            onNavigate('results');
                          }}
                        >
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
    </div>
  );
}

