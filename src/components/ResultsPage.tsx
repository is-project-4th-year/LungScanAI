import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Alert, AlertDescription } from './ui/alert';
import { ImageWithFallback } from './figma/ImageWithFallback';
import { resultsAPI, gradcamAPI, AnalysisResponse, API_BASE_URL } from '../services/api';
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
  Activity,
  Loader2,
  AlertCircle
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
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [gradcamImageUrl, setGradcamImageUrl] = useState<string | null>(null);

  useEffect(() => {
    const loadResults = async () => {
      try {
        setIsLoading(true);
        setError('');
        
        // Try to get result from sessionStorage (from UploadPage)
        const lastResult = sessionStorage.getItem('lastAnalysisResult');
        const lastScanId = sessionStorage.getItem('lastScanId');

        console.log('Loading results. Has result:', !!lastResult, 'Has scan ID:', !!lastScanId);

        if (lastResult) {
          try {
            const result = JSON.parse(lastResult);
            console.log('Parsed result:', result);
            
            // Validate result structure
            if (!result.prediction || result.scan_id === undefined) {
              throw new Error('Invalid result data structure');
            }
            
            setAnalysisResult(result);
            
            // Don't clear sessionStorage yet - keep it for ReportPage
            // It will be cleared when navigating away from both Results and Reports

            // Load Grad-CAM image if available
            if (result.grad_cam_image_path) {
              const gradcamUrl = `${API_BASE_URL.replace('/api/v1', '')}${result.grad_cam_image_path}`;
              console.log('Setting Grad-CAM URL:', gradcamUrl);
              setGradcamImageUrl(gradcamUrl);
            } else if (lastScanId) {
              // Try to generate Grad-CAM if not already generated
              try {
                console.log('Generating Grad-CAM for scan:', lastScanId);
                const gradcamResponse = await gradcamAPI.generate(parseInt(lastScanId));
                setGradcamImageUrl(`${API_BASE_URL.replace('/api/v1', '')}${gradcamResponse.grad_cam_image_url}`);
              } catch (err) {
                console.warn('Failed to generate Grad-CAM:', err);
              }
            }
          } catch (parseError) {
            console.error('Error parsing result:', parseError);
            setError('Failed to parse analysis results. Please try uploading again.');
          }
        } else if (lastScanId) {
          // If no result but we have scan ID, fetch it
          console.log('Fetching scan result for ID:', lastScanId);
          try {
            const scan = await resultsAPI.getScanResult(parseInt(lastScanId));
            console.log('Fetched scan:', scan);
            
            if (scan.prediction) {
              setAnalysisResult({
                status: 'success',
                message: 'Analysis completed',
                scan_id: scan.id,
                prediction: scan.prediction,
                confidence: scan.confidence || 0,
                class_probabilities: scan.class_probabilities || {},
                model_used: scan.model_used || 'Unknown',
                analysis_time: scan.analysis_time || scan.upload_time || new Date().toISOString(),
                grad_cam_image_path: scan.grad_cam_image_path,
              });
              if (scan.grad_cam_image_path) {
                setGradcamImageUrl(`${API_BASE_URL.replace('/api/v1', '')}${scan.grad_cam_image_path}`);
              }
            } else {
              setError('Scan found but analysis not completed yet. Please wait and try again.');
            }
          } catch (fetchError: any) {
            console.error('Error fetching scan:', fetchError);
            setError(fetchError.message || 'Failed to fetch scan results. Please try uploading again.');
          }
        } else {
          setError('No analysis results found. Please upload and analyze a scan first.');
        }
      } catch (err: any) {
        console.error('Unexpected error loading results:', err);
        setError(err.message || 'Failed to load results. Please try again.');
      } finally {
        setIsLoading(false);
      }
    };

    loadResults();
  }, []);

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
          <p className="text-slate-600">Loading analysis results...</p>
        </div>
      </div>
    );
  }

  if (error || !analysisResult) {
    return (
      <div className="max-w-7xl mx-auto space-y-8">
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            {error || 'No analysis results available. Please upload and analyze a scan first.'}
          </AlertDescription>
        </Alert>
        <div className="flex justify-center">
          <Button onClick={() => onNavigate('upload')} className="bg-blue-600 hover:bg-blue-700">
            Upload & Analyze Scan
          </Button>
        </div>
      </div>
    );
  }

  // Share functionality
  const handleShare = async () => {
    const shareData = {
      title: 'CT Scan Analysis Results',
      text: `Prediction: ${analysisResult.prediction}\nConfidence: ${(analysisResult.confidence * 100).toFixed(1)}%\nModel: ${analysisResult.model_used}`,
      url: window.location.href,
    };

    try {
      if (navigator.share && navigator.canShare && navigator.canShare(shareData)) {
        await navigator.share(shareData);
      } else {
        // Fallback: Copy to clipboard
        const textToShare = `CT Scan Analysis Results\n\nPrediction: ${analysisResult.prediction}\nConfidence: ${(analysisResult.confidence * 100).toFixed(1)}%\nModel: ${analysisResult.model_used}\n\nView full report: ${window.location.href}`;
        await navigator.clipboard.writeText(textToShare);
        alert('Results copied to clipboard!');
      }
    } catch (err) {
      // User cancelled or error occurred
      if (err instanceof Error && err.name !== 'AbortError') {
        // Fallback: Copy to clipboard
        const textToShare = `CT Scan Analysis Results\n\nPrediction: ${analysisResult.prediction}\nConfidence: ${(analysisResult.confidence * 100).toFixed(1)}%\nModel: ${analysisResult.model_used}\n\nView full report: ${window.location.href}`;
        try {
          await navigator.clipboard.writeText(textToShare);
          alert('Results copied to clipboard!');
        } catch (clipboardErr) {
          console.error('Failed to copy to clipboard:', clipboardErr);
          alert('Failed to share. Please copy the URL manually.');
        }
      }
    }
  };

  // Determine risk level based on prediction and confidence
  // Ensemble model uses 4-class classification: normal, adenocarcinoma, large.cell.carcinoma, squamous.cell.carcinoma
  // Also handle legacy formats: Normal, NORMAL, Benign
  const predictionLower = analysisResult.prediction?.toLowerCase() || '';
  const isLowRisk = predictionLower === 'normal' || 
                    predictionLower === 'benign' ||
                    analysisResult.prediction === 'Normal' || 
                    analysisResult.prediction === 'Benign' || 
                    analysisResult.prediction === 'NORMAL';
  const riskLevel = isLowRisk
    ? 'Low' 
    : analysisResult.confidence > 80 
    ? 'High' 
    : 'Medium';

  // Get class probabilities for display
  const classProbabilities = Object.entries(analysisResult.class_probabilities || {})
    .map(([className, prob]) => ({
      model: className,
      prediction: className,
      confidence: ((prob as number) * 100).toFixed(1),
      accuracy: 0, // Not available from API
      inference: 'N/A',
    }))
    .sort((a, b) => parseFloat(b.confidence) - parseFloat(a.confidence));

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
            Analysis Results
          </h1>
          <p className="text-lg text-slate-600 mt-2">
            CT scan analyzed using {analysisResult.model_used} • {new Date(analysisResult.analysis_time).toLocaleString()}
          </p>
          {currentPatient && (
            <p className="text-sm text-slate-500 mt-1">
              Patient: {currentPatient.firstName} {currentPatient.lastName} ({currentPatient.patientId})
            </p>
          )}
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" size="sm" onClick={handleShare}>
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
      <Card className={`border-l-4 ${isLowRisk ? 'border-l-green-500' : 'border-l-red-500'}`}>
        <CardContent className="p-6">
          <div className="grid md:grid-cols-4 gap-6">
            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                {isLowRisk ? (
                  <CheckCircle className="w-5 h-5 text-green-600" />
                ) : (
                  <AlertTriangle className="w-5 h-5 text-red-600" />
                )}
                <span className="text-sm font-medium text-slate-600">PREDICTION</span>
              </div>
              <div className="flex items-center space-x-3">
                <Badge variant={isLowRisk ? 'secondary' : 'destructive'} className="px-3 py-1">
                  {analysisResult.prediction}
                </Badge>
                <span className="text-sm text-slate-500">
                  {isLowRisk 
                    ? 'No Cancer Detected' 
                    : 'Lung Cancer Detected'}
                </span>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <Target className="w-5 h-5 text-blue-600" />
                <span className="text-sm font-medium text-slate-600">CONFIDENCE</span>
              </div>
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <span className="text-2xl font-bold text-slate-900">{(analysisResult.confidence * 100).toFixed(1)}%</span>
                  <Badge variant="secondary">{riskLevel}</Badge>
                </div>
                <Progress value={analysisResult.confidence * 100} className="h-2" />
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <Activity className="w-5 h-5 text-green-600" />
                <span className="text-sm font-medium text-slate-600">RISK LEVEL</span>
              </div>
              <div>
                <Badge variant={riskLevel === 'High' ? 'destructive' : riskLevel === 'Medium' ? 'secondary' : 'default'} className="px-3 py-1">
                  {riskLevel} Risk
                </Badge>
                <p className="text-sm text-slate-500 mt-1">
                  {riskLevel === 'High' ? 'Recommend immediate consultation' : riskLevel === 'Medium' ? 'Follow-up recommended' : 'Continue routine screening'}
                </p>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <Brain className="w-5 h-5 text-purple-600" />
                <span className="text-sm font-medium text-slate-600">MODEL USED</span>
              </div>
              <div>
                <p className="font-medium text-slate-900">{analysisResult.model_used}</p>
                <p className="text-sm text-slate-500">Analysis completed</p>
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
              {gradcamImageUrl ? (
                <>
                  <div className="grid md:grid-cols-1 gap-6">
                    <div className="space-y-3">
                      <h4 className="font-medium text-slate-900">Grad-CAM Heatmap Visualization</h4>
                      <div className="bg-slate-100 rounded-lg aspect-square flex items-center justify-center overflow-hidden">
                        <img
                          src={gradcamImageUrl}
                          alt="Grad-CAM Heatmap"
                          className="w-full h-full object-contain rounded-lg"
                          onError={(e) => {
                            console.error('Failed to load Grad-CAM image');
                            e.currentTarget.style.display = 'none';
                          }}
                        />
                      </div>
                    </div>
                  </div>
                  <div className="bg-blue-50 rounded-lg p-4">
                    <p className="text-sm text-blue-800">
                      <strong>Interpretation:</strong> The heatmap shows areas where the AI model focused most 
                      when making its prediction. Red/yellow regions indicate higher activation, suggesting 
                      areas of interest for the classification.
                    </p>
                  </div>
                </>
              ) : (
                <div className="bg-amber-50 rounded-lg p-4">
                  <p className="text-sm text-amber-800">
                    Grad-CAM visualization is not available for this scan. It may not have been generated during analysis.
                  </p>
                </div>
              )}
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
              {classProbabilities.length > 0 ? (
                classProbabilities.map((item, index) => (
                  <TableRow key={index}>
                    <TableCell className="font-medium">{item.model}</TableCell>
                    <TableCell>
                      <Badge variant={
                        (item.prediction?.toLowerCase() === 'normal' || 
                         item.prediction === 'Normal' || 
                         item.prediction === 'NORMAL' || 
                         item.prediction?.toLowerCase() === 'benign' || 
                         item.prediction === 'Benign') 
                        ? 'secondary' 
                        : 'destructive'
                      }>
                        {item.prediction}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        <span>{item.confidence}%</span>
                        <Progress value={parseFloat(item.confidence)} className="w-16 h-2" />
                      </div>
                    </TableCell>
                    <TableCell>N/A</TableCell>
                    <TableCell>
                      <div className="flex items-center space-x-1">
                        <Zap className="w-3 h-3 text-green-600" />
                        <span>{item.inference}</span>
                      </div>
                    </TableCell>
                  </TableRow>
                ))
              ) : (
                <TableRow>
                  <TableCell colSpan={5} className="text-center text-slate-500">
                    No class probabilities available
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Class Probabilities */}
      {Object.keys(analysisResult.class_probabilities || {}).length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Target className="w-5 h-5 text-blue-600" />
              <span>All Class Probabilities</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-3 gap-6">
              {Object.entries(analysisResult.class_probabilities || {}).map(([className, prob], index) => (
                <div key={index} className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="font-medium text-slate-900">{className}</span>
                    <span className="text-sm text-slate-500">Probability</span>
                  </div>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-lg font-bold text-slate-900">
                        {((prob as number) * 100).toFixed(1)}%
                      </span>
                    </div>
                    <Progress value={(prob as number) * 100} className="h-2" />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* AI Analysis & Recommendations */}
      {analysisResult.recommendations && (
        <Card className="border-l-4 border-l-blue-500">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Brain className="w-5 h-5 text-blue-600" />
              <span>AI Analysis & Recommendations</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Summary */}
            <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
              <h4 className="font-semibold text-blue-900 mb-2">Summary</h4>
              <p className="text-blue-800">{analysisResult.recommendations.summary}</p>
            </div>

            {/* Detailed Analysis */}
            <div className="space-y-2">
              <h4 className="font-semibold text-slate-900">Detailed Analysis</h4>
              <p className="text-slate-700 leading-relaxed">{analysisResult.recommendations.detailed_analysis}</p>
            </div>

            {/* Confidence Interpretation */}
            {analysisResult.recommendations.confidence_interpretation && (
              <div className="bg-slate-50 rounded-lg p-4 border border-slate-200">
                <h4 className="font-semibold text-slate-900 mb-2">Confidence Interpretation</h4>
                <p className="text-slate-700">{analysisResult.recommendations.confidence_interpretation}</p>
              </div>
            )}

            {/* Key Findings */}
            {analysisResult.recommendations.key_findings && analysisResult.recommendations.key_findings.length > 0 && (
              <div className="space-y-2">
                <h4 className="font-semibold text-slate-900">Key Findings</h4>
                <ul className="list-disc list-inside space-y-1 text-slate-700">
                  {analysisResult.recommendations.key_findings.map((finding: string, index: number) => (
                    <li key={index}>{finding}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recommendations */}
            {analysisResult.recommendations.recommendations && analysisResult.recommendations.recommendations.length > 0 && (
              <div className="space-y-4">
                <h4 className="font-semibold text-slate-900">Recommendations</h4>
                <div className="space-y-3">
                  {analysisResult.recommendations.recommendations.map((rec: any, index: number) => {
                    const priorityColors: Record<string, string> = {
                      urgent: 'border-red-500 bg-red-50',
                      high: 'border-orange-500 bg-orange-50',
                      routine: 'border-blue-500 bg-blue-50',
                      informational: 'border-slate-300 bg-slate-50'
                    };
                    const priorityColor = priorityColors[rec.priority] || 'border-slate-300 bg-slate-50';
                    
                    return (
                      <div key={index} className={`rounded-lg p-4 border-l-4 ${priorityColor}`}>
                        <div className="flex justify-between items-start mb-2">
                          <h5 className="font-semibold text-slate-900">{rec.title}</h5>
                          <Badge variant={rec.priority === 'urgent' ? 'destructive' : rec.priority === 'high' ? 'secondary' : 'default'}>
                            {rec.priority}
                          </Badge>
                        </div>
                        <p className="text-slate-700 mb-2 whitespace-pre-line">{rec.description}</p>
                        <div className="flex items-center text-sm text-slate-600">
                          <span className="font-medium">Timeline: </span>
                          <span>{rec.timeline}</span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Next Steps */}
            {analysisResult.recommendations.next_steps && analysisResult.recommendations.next_steps.length > 0 && (
              <div className="space-y-2">
                <h4 className="font-semibold text-slate-900">Next Steps</h4>
                <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                  <ol className="list-decimal list-inside space-y-2 text-slate-700">
                    {analysisResult.recommendations.next_steps.map((step: string, index: number) => (
                      <li key={index}>{step}</li>
                    ))}
                  </ol>
                </div>
              </div>
            )}

            {/* Additional Notes */}
            {analysisResult.recommendations.additional_notes && (
              <div className="bg-purple-50 rounded-lg p-4 border border-purple-200">
                <h4 className="font-semibold text-purple-900 mb-2">Additional Information</h4>
                <p className="text-purple-800">{analysisResult.recommendations.additional_notes}</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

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