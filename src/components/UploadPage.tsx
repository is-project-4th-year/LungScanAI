import React, { useState, useEffect, useCallback } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Label } from './ui/label';
import { Alert, AlertDescription } from './ui/alert';
import { Upload, FileImage, Brain, Settings, Info, AlertCircle, Loader2, RefreshCw } from 'lucide-react';
import { Badge } from './ui/badge';
import { uploadAPI, analysisAPI, predictionAPI, patientsAPI, Patient } from '../services/api';

interface PatientData {
  patientId: string;
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  dateOfBirth: string;
}

interface UploadPageProps {
  onNavigate: (page: string) => void;
  currentPatient: PatientData | null;
}

export function UploadPage({ onNavigate, currentPatient }: UploadPageProps) {
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [dragActive, setDragActive] = useState(false);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [availableModels, setAvailableModels] = useState<string[]>([]);
  const [generateGradcam, setGenerateGradcam] = useState(true);
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedPatientId, setSelectedPatientId] = useState<number | undefined>(undefined);
  const [isLoadingPatients, setIsLoadingPatients] = useState(false);

  // Check if user is admin and redirect - only clinicians can upload scans
  useEffect(() => {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
      try {
        const userData = JSON.parse(savedUser);
        setCurrentUser(userData);
        if (userData.is_admin) {
          // Admins should not have access to upload page
          onNavigate('home');
        }
      } catch (err) {
        console.error('Failed to parse user data:', err);
      }
    }
  }, [onNavigate]);

  // Helper function to determine if patient is high-risk
  const isHighRiskPatient = (patient: Patient): boolean => {
    let riskScore = 0;
    
    // Age >= 55
    if (patient.age && patient.age >= 55) {
      riskScore += 1;
    }
    
    // Smoking status
    if (patient.smoking_status) {
      if (patient.smoking_status.toLowerCase() === 'current') {
        riskScore += 2;
        if (patient.pack_years && patient.pack_years >= 20) {
          riskScore += 1;
        }
      } else if (patient.smoking_status.toLowerCase() === 'former') {
        riskScore += 1;
        if (patient.pack_years && patient.pack_years >= 20) {
          riskScore += 1;
        }
      }
    }
    
    // Family history
    if (patient.family_history_lung_cancer) {
      riskScore += 1;
    }
    
    // Symptoms present
    if (patient.symptoms && patient.symptoms.length > 0) {
      riskScore += 1;
    }
    
    // High-risk if score >= 2
    return riskScore >= 2;
  };

  // Function to fetch patients - memoized with useCallback
  const fetchPatients = useCallback(async () => {
    console.log('🔄 Fetching patients...');
    setIsLoadingPatients(true);
    try {
      const patientList = await patientsAPI.getAll();
      console.log('✅ Patients fetched:', patientList.length);
      // Backend already sorts by risk, but we can also sort on frontend as fallback
      // Sort high-risk patients first (backend handles this, but frontend sort ensures consistency)
      const sortedPatients = [...patientList].sort((a, b) => {
        const aHighRisk = isHighRiskPatient(a);
        const bHighRisk = isHighRiskPatient(b);
        if (aHighRisk !== bHighRisk) {
          return aHighRisk ? -1 : 1; // High-risk first
        }
        return 0; // Maintain backend order within same risk category
      });
      setPatients(sortedPatients);
    } catch (err) {
      console.warn('Failed to fetch patients:', err);
      // Continue without patients - user can still upload
    } finally {
      setIsLoadingPatients(false);
    }
  }, []);

  // Fetch available models and patients on mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        const models = await analysisAPI.getAvailableModels();
        setAvailableModels(models);
        if (models.length > 0) {
          setSelectedModel(models[0]);
        }

        // Get current user info from localStorage
        const savedUser = localStorage.getItem('currentUser');
        if (savedUser) {
          setCurrentUser(JSON.parse(savedUser));
        }

        // Fetch patients for selection dropdown
        await fetchPatients();
      } catch (err: any) {
        console.error('Failed to fetch data:', err);
        setError('Failed to load models. Please refresh the page.');
      }
    };
    fetchData();
  }, []);

  // Listen for storage events to refresh patients when they're added/updated
  useEffect(() => {
    console.log('👂 Setting up patient update listeners...');
    
    const handleStorageChange = (e: StorageEvent) => {
      // Refresh patients when a patient is created/updated
      if (e.key === 'patientsUpdated') {
        console.log('📢 Storage event detected: patientsUpdated');
        fetchPatients();
        // Clear the flag
        localStorage.removeItem('patientsUpdated');
      }
    };

    // Listen for custom events from other components
    const handlePatientUpdate = () => {
      console.log('📢 Custom event detected: patientUpdated');
      fetchPatients();
    };

    window.addEventListener('storage', handleStorageChange);
    window.addEventListener('patientUpdated', handlePatientUpdate);

    // Also refresh when window gains focus (user might have created patient in another tab)
    const handleFocus = () => {
      console.log('👁️ Window focus detected, refreshing patients...');
      fetchPatients();
    };
    window.addEventListener('focus', handleFocus);

    // Also check localStorage on mount in case event was missed
    const checkForUpdates = () => {
      if (localStorage.getItem('patientsUpdated')) {
        console.log('📢 Found patientsUpdated flag in localStorage, refreshing...');
        fetchPatients();
        localStorage.removeItem('patientsUpdated');
      }
    };
    checkForUpdates();

    return () => {
      window.removeEventListener('storage', handleStorageChange);
      window.removeEventListener('patientUpdated', handlePatientUpdate);
      window.removeEventListener('focus', handleFocus);
    };
  }, [fetchPatients]); // Add fetchPatients to dependencies

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type.startsWith('image/')) {
        setUploadedFile(file);
      }
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setUploadedFile(e.target.files[0]);
    }
  };

  const handleAnalyze = async () => {
    if (!uploadedFile) {
      setError('Please select a file to upload.');
      return;
    }

    if (!selectedModel) {
      setError('Please select a model.');
      return;
    }

    setIsLoading(true);
    setError('');

    try {
      // Check if using ONNX DenseNet121 model
      const isDenseNet121 = selectedModel.includes('DenseNet121') || selectedModel === 'DenseNet121';

      if (isDenseNet121) {
        // For Ensemble model: Use prediction endpoint directly
        console.log('Using Ensemble model (DenseNet121 + ResNet50) for prediction...', uploadedFile.name);
        // The prediction endpoint accepts patient_id via FormData, but we'll pass it if needed
        // For now, the backend will auto-fetch patient from the uploaded scan's patient_id
        const predictionResult = await predictionAPI.predict(uploadedFile, selectedPatientId);
        console.log('Prediction completed:', predictionResult);

        // Convert prediction response to AnalysisResponse format for compatibility
        // Ensemble model returns 4-class classification with class_probabilities
        const analysisResult = {
          status: predictionResult.status,
          message: predictionResult.message,
          scan_id: predictionResult.scan_id || 0, // Use actual scan_id from database (scan is now saved)
          prediction: predictionResult.prediction,
          confidence: predictionResult.confidence,
          class_probabilities: predictionResult.class_probabilities || {
            // Fallback: use all_scores if class_probabilities not available
            ...(predictionResult.all_scores ? 
              {
                'adenocarcinoma': predictionResult.all_scores[0] || 0,
                'large.cell.carcinoma': predictionResult.all_scores[1] || 0,
                'normal': predictionResult.all_scores[2] || 0,
                'squamous.cell.carcinoma': predictionResult.all_scores[3] || 0
              } : {}
            )
          },
          model_used: selectedModel || 'Ensemble (DenseNet121 + ResNet50)',
          analysis_time: new Date().toISOString(),
          grad_cam_image_path: predictionResult.grad_cam_image_path || undefined,
          recommendations: predictionResult.recommendations || undefined,
        };

        // Store result in sessionStorage for ResultsPage
        sessionStorage.setItem('lastAnalysisResult', JSON.stringify(analysisResult));
        sessionStorage.setItem('lastScanId', (predictionResult.scan_id || 0).toString());
        sessionStorage.setItem('isDenseNet121', 'true');

        console.log('Navigating to results page...');
        onNavigate('results');
      } else {
        // For Keras models: Use existing flow (upload, then analyze)
        console.log('Uploading file...', uploadedFile.name);
        const scan = await uploadAPI.uploadScan(
          uploadedFile,
          selectedPatientId, // Use selected patient ID, or undefined for auto-create
          selectedModel
        );
        console.log('File uploaded successfully. Scan ID:', scan.id);

        console.log('Starting analysis...');
        const analysisResult = await analysisAPI.analyze(
          scan.id,
          selectedModel,
          generateGradcam
        );
        console.log('Analysis completed:', analysisResult);

        // Navigate to results page with the analysis result
        sessionStorage.setItem('lastAnalysisResult', JSON.stringify(analysisResult));
        sessionStorage.setItem('lastScanId', scan.id.toString());
        sessionStorage.setItem('isDenseNet121', 'false');
        
        console.log('Navigating to results page...');
        onNavigate('results');
      }
    } catch (err: any) {
      console.error('Upload/Analysis error:', err);
      const errorMessage = err.message || err.detail || 'Failed to upload and analyze scan. Please try again.';
      setError(errorMessage);
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div className="text-center space-y-4">
        <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
          Upload CT Scan for Analysis
        </h1>
        <p className="text-lg text-slate-600 max-w-2xl mx-auto">
          Upload your CT scan image and select an AI model to begin the analysis process.
          Our platform supports DICOM, PNG, and JPEG formats.
        </p>
        {currentUser && (
          <div className="bg-blue-50 rounded-lg p-4 max-w-2xl mx-auto">
            <p className="text-sm text-blue-800">
              <span className="font-medium">Uploading as:</span> {currentUser.first_name} {currentUser.last_name}
              {currentUser.email && <span className="text-blue-600"> ({currentUser.email})</span>}
            </p>
            <p className="text-xs text-blue-600 mt-1">
              A patient record will be created automatically for your scan.
            </p>
          </div>
        )}
        {error && (
          <Alert variant="destructive" className="max-w-2xl mx-auto">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Upload Section */}
        <Card className="p-6">
          <CardHeader className="pb-4">
            <CardTitle className="flex items-center space-x-2">
              <Upload className="w-5 h-5 text-blue-600" />
              <span>CT Scan Upload</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Patient Selection */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label htmlFor="patient-select">Select Patient *</Label>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={fetchPatients}
                  disabled={isLoadingPatients}
                  className="h-6 px-2 text-xs"
                >
                  <RefreshCw className={`w-3 h-3 mr-1 ${isLoadingPatients ? 'animate-spin' : ''}`} />
                  Refresh
                </Button>
              </div>
              <Select
                key={`patient-select-${patients.length}`} // Force re-render when patients change
                value={selectedPatientId?.toString() || ''}
                onValueChange={(value) => setSelectedPatientId(value ? parseInt(value) : undefined)}
                disabled={isLoadingPatients}
                onOpenChange={(open) => {
                  // Refresh patients when dropdown opens to get latest list
                  if (open && !isLoadingPatients) {
                    console.log('📂 Dropdown opening, refreshing patients...');
                    fetchPatients();
                  }
                }}
              >
                <SelectTrigger id="patient-select">
                  <SelectValue placeholder={isLoadingPatients ? "Loading patients..." : "Choose a patient"} />
                </SelectTrigger>
                <SelectContent>
                  {patients.length === 0 ? (
                    <div className="p-4 text-center text-sm text-slate-500">
                      {isLoadingPatients ? (
                        <div className="flex items-center justify-center space-x-2">
                          <Loader2 className="w-4 h-4 animate-spin" />
                          <span>Loading patients...</span>
                        </div>
                      ) : (
                        <div className="space-y-2">
                          <p>No patients found.</p>
                          <p className="text-xs">Admin must create patients first.</p>
                        </div>
                      )}
                    </div>
                  ) : (
                    patients.map((patient) => {
                      const isHighRisk = isHighRiskPatient(patient);
                      return (
                        <SelectItem key={patient.id} value={patient.id.toString()}>
                          <div className="flex flex-col w-full">
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-medium">{patient.name}</span>
                              {isHighRisk && (
                                <Badge variant="destructive" className="text-xs">
                                  High Risk
                                </Badge>
                              )}
                            </div>
                            {patient.age && (
                              <span className="text-xs text-slate-500 mt-0.5">
                                Age: {patient.age} • {patient.gender}
                              </span>
                            )}
                            {isHighRisk && (
                              <span className="text-xs text-amber-600 mt-1">
                                Priority screening recommended
                              </span>
                            )}
                          </div>
                        </SelectItem>
                      );
                    })
                  )}
                </SelectContent>
              </Select>
              <p className="text-xs text-slate-500">
                Select the patient for this CT scan. The system will use their clinical data for enhanced AI analysis.
              </p>
            </div>

            {/* Drag and Drop Area */}
            <div
              className={`relative border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                dragActive
                  ? 'border-blue-500 bg-blue-50'
                  : uploadedFile
                  ? 'border-green-500 bg-green-50'
                  : 'border-slate-300 hover:border-slate-400'
              }`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              <input
                type="file"
                accept="image/*,.dcm"
                onChange={handleFileInput}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />
              
              {uploadedFile ? (
                <div className="space-y-3">
                  <FileImage className="w-12 h-12 text-green-600 mx-auto" />
                  <div>
                    <p className="font-medium text-green-700">{uploadedFile.name}</p>
                    <p className="text-sm text-green-600">
                      {(uploadedFile.size / 1024 / 1024).toFixed(2)} MB
                    </p>
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setUploadedFile(null)}
                    className="border-green-500 text-green-600 hover:bg-green-50"
                  >
                    Change File
                  </Button>
                </div>
              ) : (
                <div className="space-y-3">
                  <Upload className="w-12 h-12 text-slate-400 mx-auto" />
                  <div>
                    <p className="font-medium text-slate-700">
                      Drag and drop your CT scan here
                    </p>
                    <p className="text-sm text-slate-500 mt-1">
                      or click to browse files
                    </p>
                  </div>
                  <p className="text-xs text-slate-400">
                    Supports DICOM, PNG, JPEG (max 50MB)
                  </p>
                </div>
              )}
            </div>

            {/* Upload Instructions */}
            <div className="bg-blue-50 rounded-lg p-4">
              <div className="flex space-x-3">
                <Info className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
                <div className="space-y-2">
                  <h4 className="font-medium text-blue-900">Upload Guidelines</h4>
                  <ul className="text-sm text-blue-700 space-y-1">
                    <li>• Ensure CT scan shows clear lung structures</li>
                    <li>• Axial slices preferred for best results</li>
                    <li>• Remove patient identifying information</li>
                    <li>• High resolution images improve accuracy</li>
                  </ul>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Model Selection */}
        <Card className="p-6">
          <CardHeader className="pb-4">
            <CardTitle className="flex items-center space-x-2">
              <Brain className="w-5 h-5 text-blue-600" />
              <span>AI Model Selection</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-3">
              <Label htmlFor="model-select">Choose AI Model</Label>
              {availableModels.length > 0 ? (
                <Select value={selectedModel} onValueChange={setSelectedModel}>
                  <SelectTrigger id="model-select">
                    <SelectValue placeholder="Select an AI model for analysis" />
                  </SelectTrigger>
                  <SelectContent>
                    {availableModels.map((model) => (
                      <SelectItem key={model} value={model}>
                        {model}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              ) : (
                <div className="space-y-2">
                  <div className="border border-slate-300 rounded-md p-3 bg-slate-50">
                    <p className="text-sm text-slate-600">No models available</p>
                  </div>
                  <p className="text-sm text-amber-600">
                    ⚠️ No models are currently loaded. Please check the backend.
                  </p>
                </div>
              )}
            </div>

            {selectedModel && (
              <div className="bg-slate-50 rounded-lg p-4">
                <h4 className="font-medium text-slate-900 mb-2">Selected Model</h4>
                <div className="text-sm text-slate-600 space-y-1">
                  <p><span className="font-medium">Model:</span> {selectedModel}</p>
                  <p className="text-xs text-slate-500">Analysis will begin after upload</p>
                </div>
              </div>
            )}

            {/* Analysis Settings */}
            <div className="space-y-4 pt-4 border-t">
              <h4 className="font-medium text-slate-900 flex items-center space-x-2">
                <Settings className="w-4 h-4" />
                <span>Analysis Options</span>
              </h4>
              <div className="space-y-3">
                <label className="flex items-center space-x-3">
                  <input
                    type="checkbox"
                    checked={generateGradcam}
                    onChange={(e) => setGenerateGradcam(e.target.checked)}
                    className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm text-slate-700">Generate Grad-CAM visualization</span>
                </label>
                <label className="flex items-center space-x-3">
                  <input
                    type="checkbox"
                    defaultChecked
                    className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm text-slate-700">Generate attention maps</span>
                </label>
                <label className="flex items-center space-x-3">
                  <input
                    type="checkbox"
                    defaultChecked
                    className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm text-slate-700">Include confidence intervals</span>
                </label>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Action Buttons */}
      <div className="flex justify-center space-x-4 pt-8">
        <Button
          variant="outline"
          size="lg"
          onClick={() => onNavigate('home')}
        >
          Cancel
        </Button>
        <Button
          size="lg"
          onClick={handleAnalyze}
          disabled={!uploadedFile || !selectedModel || isLoading}
          className="bg-blue-600 hover:bg-blue-700 text-white px-8"
        >
          {isLoading ? (
            <>
              <Loader2 className="w-5 h-5 mr-2 animate-spin" />
              Uploading & Analyzing...
            </>
          ) : (
            <>
              <Brain className="w-5 h-5 mr-2" />
              Analyze Scan
            </>
          )}
        </Button>
      </div>
    </div>
  );
}