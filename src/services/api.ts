/**
 * API Service for LungScan AI Backend
 * Handles all HTTP requests to the backend API
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Types
export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  specialty?: string;
  phone?: string;
  is_active: boolean;
  is_admin: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Patient {
  id: number;
  user_id: number;
  name: string;
  age: number;
  gender: string;
  date_of_birth: string;
  email?: string;
  phone?: string;
  medical_history?: string;
  // Clinical data for multi-modal AI
  smoking_status?: string;  // 'current', 'former', 'never'
  pack_years?: number;
  years_since_quit?: number;
  symptoms?: string[];  // ['cough', 'hemoptysis', 'weight_loss', 'chest_pain']
  family_history_lung_cancer?: boolean;
  genetic_markers?: Record<string, string>;
  created_at: string;
  updated_at: string;
}

export interface CTScan {
  id: number;
  patient_id: number;
  user_id: number;
  filename: string;
  file_path: string;
  file_size?: number;
  model_used?: string;
  prediction?: string;
  confidence?: number;
  class_probabilities?: Record<string, number>;
  grad_cam_image_path?: string;
  upload_time: string;
  analysis_time?: string;
}

export interface RecommendationItem {
  priority: 'urgent' | 'high' | 'routine' | 'informational';
  title: string;
  description: string;
  timeline: string;
}

export interface Recommendations {
  summary: string;
  detailed_analysis: string;
  confidence_interpretation?: string;
  key_findings: string[];
  recommendations: RecommendationItem[];
  next_steps: string[];
  risk_level: 'low' | 'moderate' | 'high';
  urgency: 'routine' | 'moderate' | 'high';
  additional_notes?: string;
}

export interface AnalysisResponse {
  status: string;
  message: string;
  scan_id: number;
  prediction: string;
  confidence: number;
  class_probabilities: Record<string, number>;
  model_used: string;
  analysis_time: string;
  grad_cam_image_path?: string;
  recommendations?: Recommendations;
}

// Helper function to get auth token
const getAuthToken = (): string | null => {
  return localStorage.getItem('authToken');
};

// Helper function to set auth token
const setAuthToken = (token: string): void => {
  localStorage.setItem('authToken', token);
};

// Helper function to remove auth token
const removeAuthToken = (): void => {
  localStorage.removeItem('authToken');
};

// Helper function to make authenticated requests
const apiRequest = async <T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> => {
  const token = getAuthToken();
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
};

// Auth API
export const authAPI = {
  register: async (userData: {
    username: string;
    email: string;
    password: string;
    first_name: string;
    last_name: string;
    specialty?: string;
    phone?: string;
    is_admin?: boolean;
  }): Promise<AuthResponse> => {
    const response = await apiRequest<AuthResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
    setAuthToken(response.access_token);
    return response;
  },

  login: async (username: string, password: string): Promise<AuthResponse> => {
    const response = await apiRequest<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    setAuthToken(response.access_token);
    return response;
  },

  logout: (): void => {
    removeAuthToken();
  },
};

// Patients API
export const patientsAPI = {
  create: async (patientData: {
    name: string;
    age: number;
    gender: string;
    date_of_birth: string;
    email?: string;
    phone?: string;
    medical_history?: string;
  }): Promise<Patient> => {
    return apiRequest<Patient>('/patients', {
      method: 'POST',
      body: JSON.stringify(patientData),
    });
  },

  getAll: async (skip: number = 0, limit: number = 100): Promise<Patient[]> => {
    return apiRequest<Patient[]>(`/patients?skip=${skip}&limit=${limit}`);
  },

  getById: async (patientId: number): Promise<Patient> => {
    return apiRequest<Patient>(`/patients/${patientId}`);
  },

  update: async (patientId: number, patientData: Partial<Patient>): Promise<Patient> => {
    return apiRequest<Patient>(`/patients/${patientId}`, {
      method: 'PUT',
      body: JSON.stringify(patientData),
    });
  },

  delete: async (patientId: number): Promise<void> => {
    await apiRequest<void>(`/patients/${patientId}`, {
      method: 'DELETE',
    });
  },
};

// Upload API
export const uploadAPI = {
  uploadScan: async (
    file: File,
    patientId?: number,
    modelUsed?: string
  ): Promise<CTScan> => {
    const token = getAuthToken();
    const formData = new FormData();
    formData.append('file', file);
    if (patientId) {
      formData.append('patient_id', patientId.toString());
    }
    if (modelUsed) {
      formData.append('model_used', modelUsed);
    }

    const response = await fetch(`${API_BASE_URL}/upload`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  },
};

// Analysis API
export const analysisAPI = {
  analyze: async (
    scanId: number,
    modelName?: string,
    generateGradcam: boolean = true
  ): Promise<AnalysisResponse> => {
    return apiRequest<AnalysisResponse>('/analyze', {
      method: 'POST',
      body: JSON.stringify({
        scan_id: scanId,
        model_name: modelName,
        generate_gradcam: generateGradcam,
      }),
    });
  },

  getAvailableModels: async (): Promise<string[]> => {
    const response = await apiRequest<{ models: string[] }>('/analyze/models');
    // Handle both response formats
    if (Array.isArray(response)) {
      return response;
    }
    return response.models || [];
  },
};

// Results API
export const resultsAPI = {
  getUserScans: async (
    skip: number = 0,
    limit: number = 100
  ): Promise<CTScan[]> => {
    return apiRequest<CTScan[]>(`/results?skip=${skip}&limit=${limit}`);
  },

  getPatientResults: async (
    patientId: number,
    skip: number = 0,
    limit: number = 100
  ): Promise<CTScan[]> => {
    return apiRequest<CTScan[]>(`/results/${patientId}?skip=${skip}&limit=${limit}`);
  },

  getScanResult: async (scanId: number): Promise<CTScan> => {
    return apiRequest<CTScan>(`/results/scan/${scanId}`);
  },
};

// Grad-CAM API
export const gradcamAPI = {
  generate: async (scanId: number): Promise<{ grad_cam_image_url: string }> => {
    return apiRequest<{ grad_cam_image_url: string }>(`/gradcam/${scanId}`, {
      method: 'POST',
    });
  },

  get: async (scanId: number): Promise<Blob> => {
    const token = getAuthToken();
    const response = await fetch(`${API_BASE_URL}/gradcam/${scanId}`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      throw new Error(`Failed to fetch Grad-CAM image: ${response.statusText}`);
    }

    return response.blob();
  },
};

// Metrics API
export interface ModelPerformance {
  status: string;
  total_scans: number;
  time_range_days: number;
  model_filter: string;
  overall_accuracy: number;
  average_confidence: number;
  class_distribution: Record<string, number>;
  per_class_metrics: Record<string, {
    precision: number;
    recall: number;
    f1_score: number;
    support: number;
    avg_confidence: number;
  }>;
  confusion_matrix: Record<string, Record<string, number>>;
}

export interface ModelComparison {
  status: string;
  time_range_days: number;
  models_compared: string[];
  comparison: Record<string, {
    total_scans: number;
    average_confidence: number;
    class_distribution: Record<string, number>;
    predictions_per_class: Record<string, number>;
  }>;
}

export interface Statistics {
  status: string;
  total_scans: number;
  analyzed_scans: number;
  pending_scans: number;
  most_common_prediction: {
    class: string | null;
    count: number;
  };
  average_confidence: number;
  scans_by_model: Record<string, number>;
}

export const metricsAPI = {
  getStatistics: async (): Promise<Statistics> => {
    return apiRequest<Statistics>('/metrics/statistics');
  },

  getModelPerformance: async (
    modelName?: string,
    timeRange: number = 30
  ): Promise<ModelPerformance> => {
    const params = new URLSearchParams({
      time_range: timeRange.toString(),
    });
    if (modelName) {
      params.append('model_name', modelName);
    }
    return apiRequest<ModelPerformance>(`/metrics/model-performance?${params.toString()}`);
  },

  compareModels: async (timeRange: number = 30): Promise<ModelComparison> => {
    return apiRequest<ModelComparison>(`/metrics/model-comparison?time_range=${timeRange}`);
  },
};

// Prediction API (for ONNX DenseNet121 model)
export interface PredictionResponse {
  status: string;
  message: string;
  prediction: string;
  confidence: number;
  all_scores: number[];
  class_probabilities: Record<string, number>;
  ensemble_scores?: number[];
  densenet_scores?: number[];
  resnet_scores?: number[];
  safety_threshold_triggered?: boolean;
  adenocarcinoma_probability?: number;
  grad_cam_image_path?: string;
  scan_id?: number;
  recommendations?: any;
  clinical_adjusted?: boolean;
}

// Old interface kept for reference - not used
interface PredictionResponseOld {
  status: string;
  message: string;
  prediction: string;  // 'NORMAL' or 'CANCER'
  confidence: number;
  details?: string;
}

export const predictionAPI = {
  predict: async (file: File, patientId?: number): Promise<PredictionResponse> => {
    const token = getAuthToken();
    const formData = new FormData();
    formData.append('file', file);
    if (patientId) {
      formData.append('patient_id', patientId.toString());
    }

    const response = await fetch(`${API_BASE_URL}/prediction/predict`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  },

  getModelInfo: async (): Promise<any> => {
    return apiRequest<any>('/prediction/model-info');
  },
};

// Reminders API
export interface HighRiskPatient {
  patient_id: number;
  patient_name: string;
  phone: string | null;
  email: string | null;
  age: number | null;
  risk_factors: string[];
  last_scan_date: string | null;
  last_scan_prediction: string | null;
  last_scan_confidence: number | null;
  months_since_last_scan: number | null;
  needs_reminder: boolean;
  reason: string;
}

export interface SendReminderResponse {
  success: boolean;
  message: string;
  sms_result?: any;
}

export const remindersAPI = {
  getHighRiskPatients: async (monthsSinceLastScan: number = 6): Promise<HighRiskPatient[]> => {
    return apiRequest<HighRiskPatient[]>(`/reminders/high-risk-patients?months_since_last_scan=${monthsSinceLastScan}`);
  },

  sendReminder: async (patientId: number, message?: string, reminderType: string = 'routine_screening'): Promise<SendReminderResponse> => {
    return apiRequest<SendReminderResponse>('/reminders/send', {
      method: 'POST',
      body: JSON.stringify({
        patient_id: patientId,
        message,
        reminder_type: reminderType,
      }),
    });
  },

  sendBulkReminders: async (patientIds: number[], reminderType: string = 'routine_screening'): Promise<any> => {
    return apiRequest<any>('/reminders/bulk', {
      method: 'POST',
      body: JSON.stringify({
        patient_ids: patientIds,
        reminder_type: reminderType,
      }),
    });
  },
};

// Export utility functions
export { getAuthToken, setAuthToken, removeAuthToken, API_BASE_URL };

