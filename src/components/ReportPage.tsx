import React from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { ImageWithFallback } from './figma/ImageWithFallback';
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
  BarChart3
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
  const reportData = {
    patientId: currentPatient?.patientId || "P-2024-001234",
    patientName: currentPatient ? `${currentPatient.firstName} ${currentPatient.lastName}` : "John Smith",
    dateOfBirth: currentPatient?.dateOfBirth || "1980-05-15",
    scanDate: "2024-01-15",
    reportDate: "2024-01-15",
    physician: "Dr. Sarah Johnson",
    institution: "General Hospital Radiology",
    prediction: "Positive",
    confidence: 87.3,
    model: "ResNet-50",
    riskLevel: "High"
  };

  const handleDownloadPDF = () => {
    // Mock PDF download functionality
    console.log("Downloading PDF report...");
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
          <Button variant="outline" size="sm">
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
                    <Badge variant="destructive">
                      {reportData.prediction}
                    </Badge>
                    <span className="text-sm text-slate-600">Lung Cancer Detected</span>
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
                The AI analysis of the submitted chest CT scan reveals evidence consistent with 
                malignant lung pathology. The deep learning model identified suspicious regions 
                in the upper right lobe with high confidence (87.3%).
              </p>
              <p>
                Key findings include:
              </p>
              <ul>
                <li>Irregular mass-like density in the right upper lobe</li>
                <li>Heterogeneous enhancement pattern suggestive of malignancy</li>
                <li>Associated architectural distortion</li>
                <li>Size approximately 2.3 cm x 1.8 cm based on pixel analysis</li>
              </ul>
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
                <div className="border rounded-lg bg-gradient-to-br from-blue-500 via-green-500 to-red-500 h-48 flex items-center justify-center">
                  <div className="text-white text-center">
                    <p className="font-medium">AI Attention Heatmap</p>
                    <p className="text-sm opacity-90">Red: High activation areas</p>
                  </div>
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
                  <div className="text-2xl font-bold text-slate-900">94.2%</div>
                  <div className="text-sm text-slate-600">Accuracy</div>
                </div>
              </div>
              <div className="bg-slate-50 rounded-lg p-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-slate-900">91.8%</div>
                  <div className="text-sm text-slate-600">Sensitivity</div>
                </div>
              </div>
              <div className="bg-slate-50 rounded-lg p-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-slate-900">96.1%</div>
                  <div className="text-sm text-slate-600">Specificity</div>
                </div>
              </div>
            </div>
          </div>

          <Separator />

          {/* Clinical Recommendations */}
          <div className="space-y-4">
            <h4 className="font-semibold text-slate-900 flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-amber-600" />
              <span>Clinical Recommendations</span>
            </h4>
            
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
          </div>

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