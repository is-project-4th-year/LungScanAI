import React, { useState } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { ImageWithFallback } from './figma/ImageWithFallback';
import { 
  AlertTriangle, 
  CheckCircle, 
  Eye, 
  Brain, 
  BarChart3, 
  Download, 
  Share,
  Zap,
  Target,
  Activity
} from 'lucide-react';

interface PatientData {
  patientId: string;
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  dateOfBirth: string;
}

interface ResultsPageProps {
  onNavigate: (page: string) => void;
  currentPatient: PatientData | null;
}

export function ResultsPage({ onNavigate, currentPatient }: ResultsPageProps) {
  const [selectedModel, setSelectedModel] = useState('resnet50');

  // Mock result data
  const mainResult = {
    prediction: 'Positive',
    confidence: 87.3,
    riskLevel: 'High',
    model: 'ResNet-50'
  };

  const modelComparison = [
    { model: 'ResNet-50', prediction: 'Positive', confidence: 87.3, accuracy: 94.2, inference: '2.1s' },
    { model: 'EfficientNet-B4', prediction: 'Positive', confidence: 82.1, accuracy: 93.8, inference: '1.8s' },
    { model: 'Vision Transformer', prediction: 'Positive', confidence: 91.7, accuracy: 95.1, inference: '3.2s' },
    { model: 'DenseNet-121', prediction: 'Negative', confidence: 76.4, accuracy: 92.9, inference: '2.5s' },
  ];

  const evaluationMetrics = [
    { metric: 'Accuracy', value: 94.2, benchmark: 92.0 },
    { metric: 'Sensitivity', value: 91.8, benchmark: 89.0 },
    { metric: 'Specificity', value: 96.1, benchmark: 94.0 },
    { metric: 'Precision', value: 89.3, benchmark: 87.0 },
    { metric: 'F1-Score', value: 90.5, benchmark: 88.0 },
    { metric: 'ROC-AUC', value: 0.943, benchmark: 0.920 },
  ];

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
            Analysis Results
          </h1>
          <p className="text-lg text-slate-600 mt-2">
            CT scan analyzed using {mainResult.model} • Completed 2 minutes ago
          </p>
          {currentPatient && (
            <p className="text-sm text-slate-500 mt-1">
              Patient: {currentPatient.firstName} {currentPatient.lastName} ({currentPatient.patientId})
            </p>
          )}
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" size="sm">
            <Share className="w-4 h-4 mr-2" />
            Share
          </Button>
          <Button 
            variant="outline" 
            size="sm"
            onClick={() => onNavigate('reports')}
          >
            <Download className="w-4 h-4 mr-2" />
            Export Report
          </Button>
        </div>
      </div>

      {/* Main Prediction Result */}
      <Card className="border-l-4 border-l-red-500">
        <CardContent className="p-6">
          <div className="grid md:grid-cols-4 gap-6">
            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <AlertTriangle className="w-5 h-5 text-red-600" />
                <span className="text-sm font-medium text-slate-600">PREDICTION</span>
              </div>
              <div className="flex items-center space-x-3">
                <Badge variant="destructive" className="px-3 py-1">
                  {mainResult.prediction}
                </Badge>
                <span className="text-sm text-slate-500">Lung Cancer Detected</span>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <Target className="w-5 h-5 text-blue-600" />
                <span className="text-sm font-medium text-slate-600">CONFIDENCE</span>
              </div>
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <span className="text-2xl font-bold text-slate-900">{mainResult.confidence}%</span>
                  <Badge variant="secondary">High</Badge>
                </div>
                <Progress value={mainResult.confidence} className="h-2" />
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <Activity className="w-5 h-5 text-green-600" />
                <span className="text-sm font-medium text-slate-600">RISK LEVEL</span>
              </div>
              <div>
                <Badge variant="destructive" className="px-3 py-1">
                  {mainResult.riskLevel} Risk
                </Badge>
                <p className="text-sm text-slate-500 mt-1">Recommend immediate consultation</p>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <Brain className="w-5 h-5 text-purple-600" />
                <span className="text-sm font-medium text-slate-600">MODEL USED</span>
              </div>
              <div>
                <p className="font-medium text-slate-900">{mainResult.model}</p>
                <p className="text-sm text-slate-500">Validation Acc: 94.2%</p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Visualization Tabs */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Eye className="w-5 h-5 text-blue-600" />
            <span>Explainable AI Visualizations</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="gradcam" className="space-y-6">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="gradcam">Grad-CAM</TabsTrigger>
              <TabsTrigger value="attention">Attention Maps</TabsTrigger>
              <TabsTrigger value="overlay">Combined View</TabsTrigger>
            </TabsList>

            <TabsContent value="gradcam" className="space-y-4">
              <div className="grid md:grid-cols-2 gap-6">
                <div className="space-y-3">
                  <h4 className="font-medium text-slate-900">Original CT Scan</h4>
                  <div className="bg-slate-100 rounded-lg aspect-square flex items-center justify-center">
                    <ImageWithFallback
                      src="https://images.unsplash.com/photo-1581595219145-01060b2eb27d?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHxsdW5nJTIweC1yYXklMjBtZWRpY2FsfGVufDF8fHx8MTc1OTIyMTUzNnww&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
                      alt="Original CT Scan"
                      className="w-full h-full object-cover rounded-lg"
                    />
                  </div>
                </div>
                <div className="space-y-3">
                  <h4 className="font-medium text-slate-900">Grad-CAM Heatmap</h4>
                  <div className="bg-gradient-to-r from-blue-500 via-green-500 to-red-500 rounded-lg aspect-square flex items-center justify-center relative overflow-hidden">
                    <div className="absolute inset-0 bg-black bg-opacity-30"></div>
                    <div className="relative text-white text-center p-4">
                      <p className="font-medium">Heat Map Visualization</p>
                      <p className="text-sm opacity-90">Red areas indicate highest activation</p>
                    </div>
                  </div>
                </div>
              </div>
              <div className="bg-blue-50 rounded-lg p-4">
                <p className="text-sm text-blue-800">
                  <strong>Interpretation:</strong> The red regions show areas where the AI model focused most 
                  when making its prediction. The concentrated activation in the upper right lobe suggests 
                  suspicious tissue that contributed to the positive classification.
                </p>
              </div>
            </TabsContent>

            <TabsContent value="attention" className="space-y-4">
              <div className="grid md:grid-cols-2 gap-6">
                <div className="space-y-3">
                  <h4 className="font-medium text-slate-900">Attention Layer 1</h4>
                  <div className="bg-purple-100 rounded-lg aspect-square flex items-center justify-center">
                    <div className="text-center text-purple-700 p-4">
                      <p className="font-medium">Early Feature Detection</p>
                      <p className="text-sm">Basic shape and texture patterns</p>
                    </div>
                  </div>
                </div>
                <div className="space-y-3">
                  <h4 className="font-medium text-slate-900">Attention Layer 12</h4>
                  <div className="bg-orange-100 rounded-lg aspect-square flex items-center justify-center">
                    <div className="text-center text-orange-700 p-4">
                      <p className="font-medium">High-Level Features</p>
                      <p className="text-sm">Complex anatomical structures</p>
                    </div>
                  </div>
                </div>
              </div>
            </TabsContent>

            <TabsContent value="overlay" className="space-y-4">
              <div className="grid md:grid-cols-1 gap-6">
                <div className="space-y-3">
                  <h4 className="font-medium text-slate-900">Combined Visualization</h4>
                  <div className="bg-slate-200 rounded-lg aspect-video flex items-center justify-center">
                    <div className="text-center text-slate-600 p-4">
                      <p className="font-medium">Overlay Visualization</p>
                      <p className="text-sm">Original scan with AI attention overlay</p>
                    </div>
                  </div>
                </div>
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      {/* Model Comparison */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <BarChart3 className="w-5 h-5 text-blue-600" />
            <span>Model Comparison</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Model</TableHead>
                <TableHead>Prediction</TableHead>
                <TableHead>Confidence</TableHead>
                <TableHead>Accuracy</TableHead>
                <TableHead>Inference Time</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {modelComparison.map((model, index) => (
                <TableRow key={index}>
                  <TableCell className="font-medium">{model.model}</TableCell>
                  <TableCell>
                    <Badge variant={model.prediction === 'Positive' ? 'destructive' : 'secondary'}>
                      {model.prediction}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center space-x-2">
                      <span>{model.confidence}%</span>
                      <Progress value={model.confidence} className="w-16 h-2" />
                    </div>
                  </TableCell>
                  <TableCell>{model.accuracy}%</TableCell>
                  <TableCell>
                    <div className="flex items-center space-x-1">
                      <Zap className="w-3 h-3 text-green-600" />
                      <span>{model.inference}</span>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Evaluation Metrics */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Target className="w-5 h-5 text-blue-600" />
            <span>Performance Metrics</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-3 gap-6">
            {evaluationMetrics.map((metric, index) => (
              <div key={index} className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="font-medium text-slate-900">{metric.metric}</span>
                  <span className="text-sm text-slate-500">vs. Benchmark</span>
                </div>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-lg font-bold text-slate-900">
                      {metric.value < 1 ? metric.value.toFixed(3) : `${metric.value}%`}
                    </span>
                    <span className="text-sm text-slate-500">
                      {metric.benchmark < 1 ? metric.benchmark.toFixed(3) : `${metric.benchmark}%`}
                    </span>
                  </div>
                  <Progress 
                    value={metric.value < 1 ? metric.value * 100 : metric.value} 
                    className="h-2"
                  />
                  <div className="flex items-center space-x-1">
                    <CheckCircle className="w-3 h-3 text-green-600" />
                    <span className="text-xs text-green-600">Above benchmark</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Action Buttons */}
      <div className="flex justify-center space-x-4 pt-8">
        <Button
          variant="outline"
          size="lg"
          onClick={() => onNavigate('upload')}
        >
          Analyze Another Scan
        </Button>
        <Button
          size="lg"
          onClick={() => onNavigate('reports')}
          className="bg-blue-600 hover:bg-blue-700 text-white px-8"
        >
          <Download className="w-5 h-5 mr-2" />
          Generate Report
        </Button>
      </div>
    </div>
  );
}