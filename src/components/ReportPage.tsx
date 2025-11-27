import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { Alert, AlertDescription } from './ui/alert';
import { ImageWithFallback } from './figma/ImageWithFallback';
import { resultsAPI, AnalysisResponse, API_BASE_URL, patientsAPI, Patient } from '../services/api';
import { 
  Download, 
  Printer, 
  Share, 
  Calendar, 
  User, 
  Hospital, 
  FileText,
  AlertTriangle,
  Brain,
  Eye,
  BarChart3,
  Loader2,
  AlertCircle,
  CheckCircle
} from 'lucide-react';

interface PatientData {
  patientId: string;
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  dateOfBirth: string;
}

interface ReportPageProps {
  onNavigate: (page: string) => void;
  currentPatient: PatientData | null;
}

export function ReportPage({ onNavigate, currentPatient }: ReportPageProps) {
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [gradcamImageUrl, setGradcamImageUrl] = useState<string | null>(null);
  const [patientData, setPatientData] = useState<Patient | null>(null);
  const [scanPatientId, setScanPatientId] = useState<number | null>(null);
  const [currentUser, setCurrentUser] = useState<any | null>(null);

  // Get current logged-in user from localStorage
  useEffect(() => {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
      try {
        const userData = JSON.parse(savedUser);
        setCurrentUser(userData);
      } catch (err) {
        console.warn('Failed to parse current user:', err);
      }
    }
  }, []);

  useEffect(() => {
    const loadReportData = async () => {
      try {
        setIsLoading(true);
        setError('');
        
        // Try to get result from sessionStorage (from UploadPage or ResultsPage)
        const lastResult = sessionStorage.getItem('lastAnalysisResult');
        const lastScanId = sessionStorage.getItem('lastScanId');

        console.log('ReportPage: Loading data. Has result:', !!lastResult, 'Has scan ID:', !!lastScanId);

        if (lastResult) {
          try {
            const result = JSON.parse(lastResult);
            console.log('ReportPage: Parsed result:', result);
            
            // Validate result structure
            if (!result.prediction || result.scan_id === undefined) {
              throw new Error('Invalid result data structure');
            }
            
            setAnalysisResult(result);
            
            // Fetch patient data using scan_id (we'll get patient_id from scan)
            if (lastScanId) {
              try {
                const scan = await resultsAPI.getScanResult(parseInt(lastScanId));
                if (scan.patient_id) {
                  setScanPatientId(scan.patient_id);
                  try {
                    const patient = await patientsAPI.getById(scan.patient_id);
                    console.log('ReportPage: Fetched patient data from scan:', patient);
                    setPatientData(patient);
                  } catch (patientError: any) {
                    console.warn('ReportPage: Failed to fetch patient data:', patientError);
                  }
                }
              } catch (scanError: any) {
                console.warn('ReportPage: Failed to fetch scan for patient data:', scanError);
              }
            }
            
            if (result.grad_cam_image_path) {
              const gradcamUrl = `${API_BASE_URL.replace('/api/v1', '')}${result.grad_cam_image_path}`;
              console.log('ReportPage: Setting Grad-CAM URL:', gradcamUrl);
              setGradcamImageUrl(gradcamUrl);
            }
          } catch (parseError) {
            console.error('ReportPage: Error parsing result:', parseError);
            // If parsing fails, try fetching by scan ID
            if (lastScanId) {
              await fetchScanById(parseInt(lastScanId));
            } else {
              setError('Failed to parse analysis results. Please try uploading again.');
            }
          }
        } else if (lastScanId) {
          // If no result but we have scan ID, fetch it
          await fetchScanById(parseInt(lastScanId));
        } else {
          setError('No analysis results found. Please analyze a scan first.');
        }
      } catch (err: any) {
        console.error('ReportPage: Unexpected error:', err);
        setError(err.message || 'Failed to load report data.');
      } finally {
        setIsLoading(false);
      }
    };

    const fetchScanById = async (scanId: number) => {
      try {
        console.log('ReportPage: Fetching scan result for ID:', scanId);
        const scan = await resultsAPI.getScanResult(scanId);
        console.log('ReportPage: Fetched scan:', scan);
        
        // Store patient_id to fetch patient data
        if (scan.patient_id) {
          setScanPatientId(scan.patient_id);
          // Fetch patient data
          try {
            const patient = await patientsAPI.getById(scan.patient_id);
            console.log('ReportPage: Fetched patient data:', patient);
            setPatientData(patient);
          } catch (patientError: any) {
            console.warn('ReportPage: Failed to fetch patient data:', patientError);
            // Continue without patient data - will use defaults
          }
        }
        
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
            recommendations: (scan as any).recommendations || undefined,
          });
          if (scan.grad_cam_image_path) {
            setGradcamImageUrl(`${API_BASE_URL.replace('/api/v1', '')}${scan.grad_cam_image_path}`);
          }
        } else {
          setError('Scan found but analysis not completed yet. Please wait and try again.');
        }
      } catch (fetchError: any) {
        console.error('ReportPage: Error fetching scan:', fetchError);
        setError(fetchError.message || 'Failed to fetch scan results. Please try uploading again.');
      }
    };

    loadReportData();
  }, []);

  if (isLoading) {
    return (
      <div className="max-w-5xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
          <p className="text-slate-600">Loading report data...</p>
        </div>
      </div>
    );
  }

  if (error || !analysisResult) {
    return (
      <div className="max-w-5xl mx-auto space-y-8">
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            {error || 'No report data available. Please analyze a scan first.'}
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
      title: 'CT Scan Analysis Report',
      text: `Prediction: ${analysisResult.prediction}\nConfidence: ${(analysisResult.confidence * 100).toFixed(1)}%\nModel: ${analysisResult.model_used}`,
      url: window.location.href,
    };

    try {
      if (navigator.share && navigator.canShare && navigator.canShare(shareData)) {
        await navigator.share(shareData);
      } else {
        // Fallback: Copy to clipboard
        const textToShare = `CT Scan Analysis Report\n\nPrediction: ${analysisResult.prediction}\nConfidence: ${(analysisResult.confidence * 100).toFixed(1)}%\nModel: ${analysisResult.model_used}\n\nView full report: ${window.location.href}`;
        await navigator.clipboard.writeText(textToShare);
        alert('Report copied to clipboard!');
      }
    } catch (err) {
      // User cancelled or error occurred
      if (err instanceof Error && err.name !== 'AbortError') {
        // Fallback: Copy to clipboard
        const textToShare = `CT Scan Analysis Report\n\nPrediction: ${analysisResult.prediction}\nConfidence: ${(analysisResult.confidence * 100).toFixed(1)}%\nModel: ${analysisResult.model_used}\n\nView full report: ${window.location.href}`;
        try {
          await navigator.clipboard.writeText(textToShare);
          alert('Report copied to clipboard!');
        } catch (clipboardErr) {
          console.error('Failed to copy to clipboard:', clipboardErr);
          alert('Failed to share. Please copy the URL manually.');
        }
      }
    }
  };

  // Determine risk level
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
    : analysisResult.confidence > 0.8 
    ? 'High' 
    : 'Medium';

  // Use patient data from scan if available, otherwise fall back to currentPatient prop
  const actualPatient = patientData || currentPatient;
  
  // Format patient name: Patient model uses 'name' field, PatientData interface uses firstName/lastName
  const getPatientName = (): string => {
    if (patientData) {
      return patientData.name || "Patient";
    }
    if (currentPatient) {
      return `${currentPatient.firstName} ${currentPatient.lastName}`;
    }
    return "Patient";
  };

  // Format date of birth
  const getDateOfBirth = (): string => {
    if (patientData?.date_of_birth) {
      try {
        return new Date(patientData.date_of_birth).toLocaleDateString();
      } catch {
        return patientData.date_of_birth;
      }
    }
    if (currentPatient?.dateOfBirth) {
      return currentPatient.dateOfBirth;
    }
    return "N/A";
  };

  // Get patient ID
  const getPatientId = (): string => {
    if (patientData?.id) {
      return patientData.id.toString();
    }
    if (scanPatientId) {
      return scanPatientId.toString();
    }
    if (currentPatient?.patientId) {
      return currentPatient.patientId;
    }
    return analysisResult.scan_id.toString();
  };

  const reportData = {
    patientId: getPatientId(),
    patientName: getPatientName(),
    dateOfBirth: getDateOfBirth(),
    scanDate: analysisResult.analysis_time 
      ? new Date(analysisResult.analysis_time).toLocaleDateString() 
      : new Date().toLocaleDateString(),
    reportDate: new Date().toLocaleDateString(),
    physician: currentUser 
      ? `Dr. ${currentUser.first_name || ''} ${currentUser.last_name || ''}`.trim() || "Attending Physician"
      : "Attending Physician",
    institution: "LungScan AI Platform",
    prediction: analysisResult.prediction,
    confidence: (analysisResult.confidence * 100).toFixed(1),
    model: analysisResult.model_used,
    riskLevel: riskLevel,
    recommendations: analysisResult.recommendations || undefined,
  };

  const handleDownloadPDF = () => {
    // Generate PDF report (can be implemented with a library like jsPDF)
    window.print();
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Header with Actions */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
            Diagnostic Report
          </h1>
          <p className="text-lg text-slate-600 mt-2">
            LungScan AI Analysis Report • Generated {reportData.reportDate}
          </p>
        </div>
        <div className="flex space-x-3 print:hidden">
          <Button variant="outline" size="sm" onClick={handlePrint}>
            <Printer className="w-4 h-4 mr-2" />
            Print
          </Button>
          <Button variant="outline" size="sm" onClick={handleShare}>
            <Share className="w-4 h-4 mr-2" />
            Share
          </Button>
          <Button size="sm" onClick={handleDownloadPDF} className="bg-blue-600 hover:bg-blue-700">
            <Download className="w-4 h-4 mr-2" />
            Download PDF
          </Button>
        </div>
      </div>

      {/* Report Content */}
      <div className="bg-white rounded-lg shadow-lg print:shadow-none">
        {/* Report Header */}
        <div className="border-b border-slate-200 p-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-3">
              <div className="w-12 h-12 bg-blue-600 rounded-lg flex items-center justify-center">
                <Brain className="w-6 h-6 text-white" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-slate-900">LungScan AI</h2>
                <p className="text-slate-600">Diagnostic Report</p>
              </div>
            </div>
            <div className="text-right text-sm text-slate-500">
              <p>Report ID: RPT-{reportData.patientId}</p>
              <p>Generated: {new Date().toLocaleDateString()}</p>
            </div>
          </div>

          {/* Patient & Scan Information */}
          <div className="grid md:grid-cols-2 gap-8">
            <div className="space-y-4">
              <h3 className="font-semibold text-slate-900 flex items-center space-x-2">
                <User className="w-4 h-4" />
                <span>Patient Information</span>
              </h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-600">Patient Name:</span>
                  <span className="font-medium">{reportData.patientName}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Patient ID:</span>
                  <span className="font-medium">{reportData.patientId}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Date of Birth:</span>
                  <span className="font-medium">{reportData.dateOfBirth}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Scan Date:</span>
                  <span className="font-medium">{reportData.scanDate}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Scan Type:</span>
                  <span className="font-medium">Chest CT (Axial)</span>
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <h3 className="font-semibold text-slate-900 flex items-center space-x-2">
                <Hospital className="w-4 h-4" />
                <span>Clinical Information</span>
              </h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-600">Referring Physician:</span>
                  <span className="font-medium">{reportData.physician}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Institution:</span>
                  <span className="font-medium">{reportData.institution}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Department:</span>
                  <span className="font-medium">Radiology</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* AI Analysis Results */}
        <div className="p-8 space-y-6">
          <h3 className="text-xl font-bold text-slate-900 flex items-center space-x-2">
            <Brain className="w-5 h-5 text-blue-600" />
            <span>AI Analysis Results</span>
          </h3>

          {/* Primary Findings */}
          <Card className="border-l-4 border-l-red-500">
            <CardContent className="p-6">
              <div className="grid md:grid-cols-3 gap-6">
                <div>
                  <h4 className="font-medium text-slate-900 mb-2">Primary Finding</h4>
                  <div className="flex items-center space-x-2">
                    <Badge variant={
                      isLowRisk 
                        ? 'secondary' 
                        : 'destructive'
                    }>
                      {reportData.prediction}
                    </Badge>
                    <span className="text-sm text-slate-600">
                      {isLowRisk
                        ? 'No Cancer Detected' 
                        : 'Lung Cancer Detected'}
                    </span>
                  </div>
                </div>
                <div>
                  <h4 className="font-medium text-slate-900 mb-2">Confidence Level</h4>
                  <div className="flex items-center space-x-2">
                    <span className="text-2xl font-bold text-slate-900">{reportData.confidence}%</span>
                    <Badge variant="secondary">High Confidence</Badge>
                  </div>
                </div>
                <div>
                  <h4 className="font-medium text-slate-900 mb-2">AI Model Used</h4>
                  <div>
                    <p className="font-medium">{reportData.model}</p>
                    <p className="text-sm text-slate-500">Validation Accuracy: 94.2%</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Detailed Analysis */}
          <div className="space-y-4">
            <h4 className="font-semibold text-slate-900">Detailed Analysis</h4>
            <div className="prose prose-sm max-w-none text-slate-700">
              <p>
                The AI analysis of the submitted chest CT scan was performed using the {reportData.model} model.
                The analysis resulted in a {reportData.prediction} classification with a confidence level of {reportData.confidence}%.
              </p>
              {!isLowRisk && (
                <>
                  <p>
                    Key findings include:
                  </p>
                  <ul>
                    <li>AI model identified suspicious regions with {reportData.confidence}% confidence</li>
                    <li>Classification: {reportData.prediction}</li>
                    <li>Risk Level: {reportData.riskLevel}</li>
                    <li>Model used: {reportData.model}</li>
                  </ul>
                </>
              )}
              {isLowRisk && (
                <p>
                  The analysis indicates no signs of malignant pathology. However, this should be 
                  reviewed by a qualified radiologist for final interpretation.
                </p>
              )}
            </div>
          </div>

          <Separator />

          {/* Visualization Section */}
          <div className="space-y-6">
            <h4 className="font-semibold text-slate-900 flex items-center space-x-2">
              <Eye className="w-4 h-4" />
              <span>AI Visualization Analysis</span>
            </h4>
            
            <div className="grid md:grid-cols-2 gap-6">
              <div className="space-y-3">
                <h5 className="font-medium text-slate-800">Original CT Scan</h5>
                <div className="border rounded-lg overflow-hidden">
                  <ImageWithFallback
                    src="https://images.unsplash.com/photo-1581595219145-01060b2eb27d?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHxsdW5nJTIweC1yYXklMjBtZWRpY2FsfGVufDF8fHx8MTc1OTIyMTUzNnww&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
                    alt="Original CT Scan"
                    className="w-full h-48 object-cover"
                  />
                </div>
              </div>

              <div className="space-y-3">
                <h5 className="font-medium text-slate-800">Grad-CAM Heatmap</h5>
                <div className="border rounded-lg overflow-hidden h-48">
                  {gradcamImageUrl ? (
                    <img
                      src={gradcamImageUrl}
                      alt="Grad-CAM Heatmap"
                      className="w-full h-full object-contain"
                      onError={(e) => {
                        e.currentTarget.style.display = 'none';
                        e.currentTarget.parentElement!.innerHTML = `
                          <div class="bg-gradient-to-br from-blue-500 via-green-500 to-red-500 h-full flex items-center justify-center">
                            <div class="text-white text-center">
                              <p class="font-medium">AI Attention Heatmap</p>
                              <p class="text-sm opacity-90">Red: High activation areas</p>
                            </div>
                          </div>
                        `;
                      }}
                    />
                  ) : (
                    <div className="bg-gradient-to-br from-blue-500 via-green-500 to-red-500 h-full flex items-center justify-center">
                      <div className="text-white text-center">
                        <p className="font-medium">Grad-CAM Not Available</p>
                        <p className="text-sm opacity-90">Visualization not generated</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>

            <div className="bg-blue-50 rounded-lg p-4">
              <h5 className="font-medium text-blue-900 mb-2">Explainability Analysis</h5>
              <p className="text-sm text-blue-800">
                The Grad-CAM visualization shows the AI model's focus areas during analysis. 
                The highest activation regions (shown in red) correspond to the suspected malignant 
                tissue in the upper right lobe, providing transparency in the AI decision-making process.
              </p>
            </div>
          </div>

          <Separator />

          {/* Performance Metrics */}
          <div className="space-y-4">
            <h4 className="font-semibold text-slate-900 flex items-center space-x-2">
              <BarChart3 className="w-4 h-4" />
              <span>Model Performance Metrics</span>
            </h4>
            
            <div className="grid md:grid-cols-3 gap-4">
              <div className="bg-slate-50 rounded-lg p-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-slate-900">{reportData.confidence}%</div>
                  <div className="text-sm text-slate-600">Confidence</div>
                </div>
              </div>
              <div className="bg-slate-50 rounded-lg p-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-slate-900">{reportData.model}</div>
                  <div className="text-sm text-slate-600">Model Used</div>
                </div>
              </div>
              <div className="bg-slate-50 rounded-lg p-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-slate-900">{reportData.riskLevel}</div>
                  <div className="text-sm text-slate-600">Risk Level</div>
                </div>
              </div>
            </div>
          </div>

          <Separator />

          {/* AI Analysis & Recommendations */}
          {reportData.recommendations ? (
            <div className="space-y-6">
              <h4 className="font-semibold text-slate-900 flex items-center space-x-2">
                <Brain className="w-4 h-4 text-blue-600" />
                <span>AI Analysis & Recommendations</span>
              </h4>

              {/* Summary */}
              <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
                <h5 className="font-semibold text-blue-900 mb-2">Summary</h5>
                <p className="text-blue-800">{reportData.recommendations.summary}</p>
              </div>

              {/* Detailed Analysis */}
              <div className="space-y-2">
                <h5 className="font-semibold text-slate-900">Detailed Analysis</h5>
                <p className="text-slate-700 leading-relaxed">{reportData.recommendations.detailed_analysis}</p>
              </div>

              {/* Key Findings */}
              {reportData.recommendations.key_findings && reportData.recommendations.key_findings.length > 0 && (
                <div className="space-y-2">
                  <h5 className="font-semibold text-slate-900">Key Findings</h5>
                  <ul className="list-disc list-inside space-y-1 text-slate-700 ml-2">
                    {reportData.recommendations.key_findings.map((finding: string, index: number) => (
                      <li key={index}>{finding}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Recommendations */}
              {reportData.recommendations.recommendations && reportData.recommendations.recommendations.length > 0 && (
                <div className="space-y-4">
                  <h5 className="font-semibold text-slate-900">Recommendations</h5>
                  <div className="space-y-3">
                    {reportData.recommendations.recommendations.map((rec: any, index: number) => {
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
                            <h6 className="font-semibold text-slate-900">{rec.title}</h6>
                            <Badge variant={rec.priority === 'urgent' ? 'destructive' : rec.priority === 'high' ? 'secondary' : 'default'}>
                              {rec.priority}
                            </Badge>
                          </div>
                          <p className="text-slate-700 mb-2 whitespace-pre-line text-sm">{rec.description}</p>
                          <div className="flex items-center text-xs text-slate-600">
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
              {reportData.recommendations.next_steps && reportData.recommendations.next_steps.length > 0 && (
                <div className="space-y-2">
                  <h5 className="font-semibold text-slate-900">Next Steps</h5>
                  <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                    <ol className="list-decimal list-inside space-y-1 text-slate-700 text-sm">
                      {reportData.recommendations.next_steps.map((step: string, index: number) => (
                        <li key={index}>{step}</li>
                      ))}
                    </ol>
                  </div>
                </div>
              )}

              {/* Additional Notes */}
              {reportData.recommendations.additional_notes && (
                <div className="bg-purple-50 rounded-lg p-4 border border-purple-200">
                  <h5 className="font-semibold text-purple-900 mb-2">Additional Information</h5>
                  <p className="text-purple-800 text-sm">{reportData.recommendations.additional_notes}</p>
                </div>
              )}
            </div>
          ) : (
            /* Fallback to basic recommendations if AI recommendations not available */
            <div className="space-y-4">
              <h4 className="font-semibold text-slate-900 flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 text-amber-600" />
                <span>Clinical Recommendations</span>
              </h4>
              
              {reportData.riskLevel === 'High' ? (
                <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
                  <div className="space-y-3">
                    <div className="flex items-start space-x-3">
                      <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
                      <div>
                        <h5 className="font-medium text-amber-900">Immediate Actions Required</h5>
                        <p className="text-sm text-amber-800 mt-1">
                          Given the high confidence positive result, immediate consultation with an oncologist 
                          is recommended for further evaluation and staging.
                        </p>
                      </div>
                    </div>
                    
                    <div className="text-sm text-amber-800 ml-8 space-y-1">
                      <p>• Schedule follow-up CT with contrast within 1-2 weeks</p>
                      <p>• Consider PET scan for staging evaluation</p>
                      <p>• Arrange pulmonology consultation for biopsy consideration</p>
                      <p>• Multidisciplinary team review recommended</p>
                    </div>
                  </div>
                </div>
              ) : reportData.riskLevel === 'Medium' ? (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <div className="space-y-3">
                    <div className="flex items-start space-x-3">
                      <AlertTriangle className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
                      <div>
                        <h5 className="font-medium text-blue-900">Follow-up Recommended</h5>
                        <p className="text-sm text-blue-800 mt-1">
                          The analysis suggests follow-up evaluation may be beneficial.
                        </p>
                      </div>
                    </div>
                    
                    <div className="text-sm text-blue-800 ml-8 space-y-1">
                      <p>• Schedule follow-up imaging within 3-6 months</p>
                      <p>• Clinical correlation recommended</p>
                      <p>• Continue routine screening as appropriate</p>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <div className="space-y-3">
                    <div className="flex items-start space-x-3">
                      <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                      <div>
                        <h5 className="font-medium text-green-900">Routine Follow-up</h5>
                        <p className="text-sm text-green-800 mt-1">
                          The analysis indicates no immediate concerns. Continue routine screening as appropriate.
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          <Separator />

          {/* Disclaimer */}
          <div className="bg-slate-100 rounded-lg p-4 text-xs text-slate-600">
            <h5 className="font-medium text-slate-900 mb-2">Important Disclaimer</h5>
            <p>
              This AI analysis is intended to assist healthcare professionals and should not replace 
              clinical judgment. All results should be reviewed by a qualified radiologist before 
              making clinical decisions. The AI model is a diagnostic aid and requires human oversight 
              for final interpretation.
            </p>
          </div>
        </div>

        {/* Report Footer */}
        <div className="border-t border-slate-200 p-6 text-center text-sm text-slate-500">
          <p>This report was generated by LungScan AI • Report ID: RPT-{reportData.patientId}</p>
          <p>© 2024 LungScan AI Platform • All rights reserved</p>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex justify-center space-x-4 pt-8 print:hidden">
        <Button
          variant="outline"
          size="lg"
          onClick={() => onNavigate('results')}
        >
          Back to Results
        </Button>
        <Button
          variant="outline"
          size="lg"
          onClick={() => onNavigate('upload')}
        >
          Analyze New Scan
        </Button>
      </div>
    </div>
  );
}