import React, { useState } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { LineChart, Line, AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { 
  TrendingUp, 
  Users, 
  Brain, 
  Activity, 
  Calendar,
  Filter,
  Download,
  RefreshCw,
  AlertTriangle,
  CheckCircle,
  Clock,
  Settings
} from 'lucide-react';

interface PatientData {
  patientId: string
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  dateOfBirth: string;
}

interface DashboardPageProps {
  onNavigate: (page: string) => void;
  currentPatient: PatientData | null;
}

export function DashboardPage({ onNavigate, currentPatient }: DashboardPageProps) {
  const [timeRange, setTimeRange] = useState('30d');
  const [selectedModel, setSelectedModel] = useState('all');

  // Admin access control - only certain patient IDs can access dashboard
  const adminPatientIds = ['P-2024-001234', 'P-2024-001235'];
  const isAdmin = currentPatient && adminPatientIds.includes(currentPatient.patientId);

  if (!isAdmin) {
    return (
      <div className="max-w-2xl mx-auto text-center space-y-6">
        <div className="w-16 h-16 bg-amber-100 rounded-full flex items-center justify-center mx-auto">
          <Settings className="w-8 h-8 text-amber-600" />
        </div>
        <h1 className="text-2xl font-bold text-slate-900">Access Restricted</h1>
        <p className="text-slate-600">
          The dashboard is only available to authorized clinical staff. 
          Please contact your administrator if you need access to this section.
        </p>
        <Button onClick={() => onNavigate('home')} className="bg-blue-600 hover:bg-blue-700">
          Return to Home
        </Button>
      </div>
    );
  }

  // Mock performance data
  const performanceData = [
    { date: '2024-01-01', accuracy: 92.1, f1: 88.3, rocAuc: 0.921 },
    { date: '2024-01-08', accuracy: 93.2, f1: 89.1, rocAuc: 0.934 },
    { date: '2024-01-15', accuracy: 94.2, f1: 90.5, rocAuc: 0.943 },
    { date: '2024-01-22', accuracy: 93.8, f1: 89.8, rocAuc: 0.938 },
    { date: '2024-01-29', accuracy: 94.5, f1: 91.2, rocAuc: 0.947 },
  ];

  const volumeData = [
    { date: '2024-01-01', scans: 45, positive: 12, negative: 33 },
    { date: '2024-01-08', scans: 62, positive: 18, negative: 44 },
    { date: '2024-01-15', scans: 78, positive: 21, negative: 57 },
    { date: '2024-01-22', scans: 56, positive: 15, negative: 41 },
    { date: '2024-01-29', scans: 83, positive: 24, negative: 59 },
  ];

  const recentScans = [
    { id: 'P-2024-001234', date: '2024-01-29', result: 'Positive', confidence: 87.3, model: 'ResNet-50', status: 'Completed' },
    { id: 'P-2024-001233', date: '2024-01-29', result: 'Negative', confidence: 92.1, model: 'EfficientNet', status: 'Completed' },
    { id: 'P-2024-001232', date: '2024-01-28', result: 'Positive', confidence: 78.9, model: 'ViT-Base', status: 'Completed' },
    { id: 'P-2024-001231', date: '2024-01-28', result: 'Negative', confidence: 94.6, model: 'ResNet-50', status: 'Completed' },
    { id: 'P-2024-001230', date: '2024-01-27', result: 'Positive', confidence: 82.4, model: 'DenseNet', status: 'Processing' },
    { id: 'P-2024-001229', date: '2024-01-27', result: 'Negative', confidence: 88.7, model: 'EfficientNet', status: 'Completed' },
  ];

  const modelStats = [
    { model: 'ResNet-50', accuracy: 94.2, scans: 156, avgConfidence: 89.3 },
    { model: 'EfficientNet-B4', accuracy: 93.8, scans: 134, avgConfidence: 87.9 },
    { model: 'Vision Transformer', accuracy: 95.1, scans: 98, avgConfidence: 91.2 },
    { model: 'DenseNet-121', accuracy: 92.9, scans: 121, avgConfidence: 86.4 },
  ];

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
            Clinician Dashboard
          </h1>
          <p className="text-lg text-slate-600 mt-2">
            Model performance tracking and patient scan management
          </p>
        </div>
        <div className="flex space-x-3">
          <Select value={timeRange} onValueChange={setTimeRange}>
            <SelectTrigger className="w-32">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="7d">Last 7 days</SelectItem>
              <SelectItem value="30d">Last 30 days</SelectItem>
              <SelectItem value="90d">Last 3 months</SelectItem>
              <SelectItem value="1y">Last year</SelectItem>
            </SelectContent>
          </Select>
          <Button variant="outline" size="sm">
            <Download className="w-4 h-4 mr-2" />
            Export
          </Button>
          <Button variant="outline" size="sm">
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Total Scans</p>
                <p className="text-2xl font-bold text-slate-900">324</p>
                <p className="text-xs text-green-600 flex items-center mt-1">
                  <TrendingUp className="w-3 h-3 mr-1" />
                  +12% from last month
                </p>
              </div>
              <div className="h-12 w-12 bg-blue-100 rounded-full flex items-center justify-center">
                <Activity className="h-6 w-6 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Positive Cases</p>
                <p className="text-2xl font-bold text-slate-900">90</p>
                <p className="text-xs text-slate-500 mt-1">27.8% detection rate</p>
              </div>
              <div className="h-12 w-12 bg-red-100 rounded-full flex items-center justify-center">
                <AlertTriangle className="h-6 w-6 text-red-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Avg Confidence</p>
                <p className="text-2xl font-bold text-slate-900">88.7%</p>
                <p className="text-xs text-green-600 flex items-center mt-1">
                  <TrendingUp className="w-3 h-3 mr-1" />
                  +2.3% from last month
                </p>
              </div>
              <div className="h-12 w-12 bg-green-100 rounded-full flex items-center justify-center">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-600">Active Models</p>
                <p className="text-2xl font-bold text-slate-900">4</p>
                <p className="text-xs text-slate-500 mt-1">All performing well</p>
              </div>
              <div className="h-12 w-12 bg-purple-100 rounded-full flex items-center justify-center">
                <Brain className="h-6 w-6 text-purple-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Performance Charts */}
      <Tabs defaultValue="performance" className="space-y-6">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="performance">Model Performance</TabsTrigger>
          <TabsTrigger value="volume">Scan Volume</TabsTrigger>
          <TabsTrigger value="models">Model Comparison</TabsTrigger>
        </TabsList>

        <TabsContent value="performance" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <TrendingUp className="w-5 h-5 text-blue-600" />
                <span>Model Performance Trends</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={performanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis domain={[85, 100]} />
                    <Tooltip />
                    <Line 
                      type="monotone" 
                      dataKey="accuracy" 
                      stroke="#3b82f6" 
                      strokeWidth={2}
                      name="Accuracy (%)"
                    />
                    <Line 
                      type="monotone" 
                      dataKey="f1" 
                      stroke="#10b981" 
                      strokeWidth={2}
                      name="F1-Score (%)"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="volume" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Activity className="w-5 h-5 text-blue-600" />
                <span>Scan Volume & Results</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={volumeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Area 
                      type="monotone" 
                      dataKey="negative" 
                      stackId="1"
                      stroke="#10b981" 
                      fill="#10b981"
                      name="Negative Cases"
                    />
                    <Area 
                      type="monotone" 
                      dataKey="positive" 
                      stackId="1"
                      stroke="#ef4444" 
                      fill="#ef4444"
                      name="Positive Cases"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="models" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Brain className="w-5 h-5 text-blue-600" />
                <span>Model Performance Comparison</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={modelStats}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="model" />
                    <YAxis domain={[85, 100]} />
                    <Tooltip />
                    <Bar dataKey="accuracy" fill="#3b82f6" name="Accuracy (%)" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Recent Scans Table */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="flex items-center space-x-2">
            <Users className="w-5 h-5 text-blue-600" />
            <span>Recent Patient Scans</span>
          </CardTitle>
          <div className="flex space-x-2">
            <Select value={selectedModel} onValueChange={setSelectedModel}>
              <SelectTrigger className="w-40">
                <SelectValue placeholder="Filter by model" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Models</SelectItem>
                <SelectItem value="resnet">ResNet-50</SelectItem>
                <SelectItem value="efficientnet">EfficientNet</SelectItem>
                <SelectItem value="vit">Vision Transformer</SelectItem>
                <SelectItem value="densenet">DenseNet</SelectItem>
              </SelectContent>
            </Select>
            <Button variant="outline" size="sm">
              <Filter className="w-4 h-4 mr-2" />
              Filter
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Patient ID</TableHead>
                <TableHead>Scan Date</TableHead>
                <TableHead>Result</TableHead>
                <TableHead>Confidence</TableHead>
                <TableHead>AI Model</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {recentScans.map((scan, index) => (
                <TableRow key={index}>
                  <TableCell className="font-medium">{scan.id}</TableCell>
                  <TableCell>
                    <div className="flex items-center space-x-2">
                      <Calendar className="w-4 h-4 text-slate-400" />
                      <span>{scan.date}</span>
                    </div>
                  </TableCell>
                  <TableCell>
                    <Badge variant={scan.result === 'Positive' ? 'destructive' : 'secondary'}>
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
                        <Clock className="w-4 h-4 text-amber-600" />
                      )}
                      <span className="text-sm">{scan.status}</span>
                    </div>
                  </TableCell>
                  <TableCell>
                    <div className="flex space-x-2">
                      <Button 
                        variant="outline" 
                        size="sm"
                        onClick={() => onNavigate('results')}
                      >
                        View
                      </Button>
                      <Button 
                        variant="outline" 
                        size="sm"
                        onClick={() => onNavigate('reports')}
                      >
                        Report
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Model Retraining Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Settings className="w-5 h-5 text-blue-600" />
            <span>Model Management</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-4">
              <h4 className="font-medium text-slate-900">Model Retraining</h4>
              <p className="text-sm text-slate-600">
                Retrain models with new data to improve performance and adapt to new patterns.
              </p>
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Last retrain:</span>
                  <span className="font-medium">15 days ago</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span>New samples since:</span>
                  <span className="font-medium">324 scans</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span>Recommended action:</span>
                  <Badge variant="secondary">Ready for retraining</Badge>
                </div>
              </div>
              <Button className="w-full bg-blue-600 hover:bg-blue-700">
                <RefreshCw className="w-4 h-4 mr-2" />
                Schedule Retraining
              </Button>
            </div>

            <div className="space-y-4">
              <h4 className="font-medium text-slate-900">Performance Monitoring</h4>
              <p className="text-sm text-slate-600">
                Real-time monitoring of model performance and data drift detection.
              </p>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Data drift detection:</span>
                  <Badge variant="secondary">Normal</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Performance stability:</span>
                  <Badge variant="secondary">Stable</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Alert threshold:</span>
                  <span className="text-sm font-medium">±5% accuracy</span>
                </div>
              </div>
              <Button variant="outline" className="w-full">
                <Settings className="w-4 h-4 mr-2" />
                Configure Alerts
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}