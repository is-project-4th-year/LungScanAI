import React, { useState } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Label } from './ui/label';
import { Upload, FileImage, Brain, Settings, Info } from 'lucide-react';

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

  const aiModels = [
    { value: 'resnet50', label: 'ResNet-50', description: 'Proven architecture with excellent accuracy' },
    { value: 'resnet101', label: 'ResNet-101', description: 'Deeper network for complex pattern recognition' },
    { value: 'efficientnet-b4', label: 'EfficientNet-B4', description: 'Optimized for efficiency and performance' },
    { value: 'efficientnet-b7', label: 'EfficientNet-B7', description: 'Highest accuracy with computational cost' },
    { value: 'vit-base', label: 'Vision Transformer (Base)', description: 'Attention-based model for detailed analysis' },
    { value: 'vit-large', label: 'Vision Transformer (Large)', description: 'State-of-the-art transformer architecture' },
    { value: 'densenet121', label: 'DenseNet-121', description: 'Dense connections for feature reuse' },
    { value: 'mobilenet-v3', label: 'MobileNet-V3', description: 'Lightweight model for fast inference' },
  ];

  const handleAnalyze = () => {
    if (uploadedFile && selectedModel) {
      onNavigate('results');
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
        {currentPatient && (
          <div className="bg-blue-50 rounded-lg p-4 max-w-md mx-auto">
            <p className="text-sm text-blue-800">
              <span className="font-medium">Patient:</span> {currentPatient.firstName} {currentPatient.lastName}
            </p>
            <p className="text-sm text-blue-600">ID: {currentPatient.patientId}</p>
          </div>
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
              <Select value={selectedModel} onValueChange={setSelectedModel}>
                <SelectTrigger id="model-select">
                  <SelectValue placeholder="Select an AI model for analysis" />
                </SelectTrigger>
                <SelectContent>
                  {aiModels.map((model) => (
                    <SelectItem key={model.value} value={model.value}>
                      <div>
                        <div className="font-medium">{model.label}</div>
                        <div className="text-sm text-slate-500">{model.description}</div>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {selectedModel && (
              <div className="bg-slate-50 rounded-lg p-4">
                <h4 className="font-medium text-slate-900 mb-2">Model Details</h4>
                <div className="text-sm text-slate-600 space-y-1">
                  <p><span className="font-medium">Architecture:</span> {aiModels.find(m => m.value === selectedModel)?.label}</p>
                  <p><span className="font-medium">Training Data:</span> 50,000+ CT scans</p>
                  <p><span className="font-medium">Validation Accuracy:</span> 94.2%</p>
                  <p><span className="font-medium">Inference Time:</span> ~2-5 seconds</p>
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
                    defaultChecked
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
          disabled={!uploadedFile || !selectedModel}
          className="bg-blue-600 hover:bg-blue-700 text-white px-8"
        >
          <Brain className="w-5 h-5 mr-2" />
          Analyze Scan
        </Button>
      </div>
    </div>
  );
}