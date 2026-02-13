import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Alert, AlertDescription } from './ui/alert';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Badge } from './ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Textarea } from './ui/textarea';
import { patientsAPI, Patient } from '../services/api';
import { 
  Users, 
  Plus, 
  Edit, 
  Trash2, 
  Loader2, 
  AlertCircle, 
  CheckCircle,
  User,
  Calendar,
  Phone,
  Mail
} from 'lucide-react';

interface PatientData {
  patientId: string;
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  dateOfBirth: string;
}

interface PatientsPageProps {
  onNavigate: (page: string) => void;
  currentPatient: PatientData | null;
}

export function PatientsPage({ onNavigate, currentPatient }: PatientsPageProps) {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false);
  const [editingPatient, setEditingPatient] = useState<Patient | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [currentUser, setCurrentUser] = useState<any>(null);

  // Check if user is admin
  useEffect(() => {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
      const user = JSON.parse(savedUser);
      setCurrentUser(user);
      if (!user.is_admin) {
        // Redirect non-admin users
        onNavigate('home');
      }
    }
  }, [onNavigate]);

  const [formData, setFormData] = useState({
    name: '',
    age: '',
    gender: '',
    date_of_birth: '',
    email: '',
    phone: '',
    medical_history: '',
    // Clinical data for multi-modal AI
    smoking_status: '',
    pack_years: '',
    years_since_quit: '',
    symptoms: [] as string[],
    family_history_lung_cancer: false,
  });

  useEffect(() => {
    fetchPatients();
  }, []);

  const fetchPatients = async () => {
    try {
      setIsLoading(true);
      setError('');
      const patientList = await patientsAPI.getAll();
      setPatients(patientList);
    } catch (err: any) {
      setError(err.message || 'Failed to load patients.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleInputChange = (field: string, value: string) => {
    const newFormData = { ...formData, [field]: value };
    
    // Auto-calculate age from date of birth
    if (field === 'date_of_birth' && value) {
      const birthDate = new Date(value);
      const today = new Date();
      let age = today.getFullYear() - birthDate.getFullYear();
      const monthDiff = today.getMonth() - birthDate.getMonth();
      if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
        age--;
      }
      newFormData.age = age.toString();
    }
    
    // Auto-calculate date of birth from age
    if (field === 'age' && value && !isNaN(parseInt(value))) {
      const age = parseInt(value);
      if (age >= 0 && age <= 150) {
        const today = new Date();
        const birthYear = today.getFullYear() - age;
        // Use January 1st as default date
        const calculatedDate = new Date(birthYear, 0, 1);
        // Format as YYYY-MM-DD for date input
        const year = calculatedDate.getFullYear();
        const month = String(calculatedDate.getMonth() + 1).padStart(2, '0');
        const day = String(calculatedDate.getDate()).padStart(2, '0');
        newFormData.date_of_birth = `${year}-${month}-${day}`;
      }
    }
    
    setFormData(newFormData);
  };

  const resetForm = () => {
    setFormData({
      name: '',
      age: '',
      gender: '',
      date_of_birth: '',
      email: '',
      phone: '',
      medical_history: '',
      smoking_status: '',
      pack_years: '',
      years_since_quit: '',
      symptoms: [],
      family_history_lung_cancer: false,
    });
    setEditingPatient(null);
    setError('');
    setSuccess('');
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError('');
    setSuccess('');

    try {
      // Validate required fields
      if (!formData.name.trim()) {
        setError('Patient name is required.');
        setIsSubmitting(false);
        return;
      }

      const patientData: any = {
        name: formData.name.trim(),
      };

      // Add optional fields if provided
      if (formData.age) {
        patientData.age = parseInt(formData.age);
      }
      if (formData.gender) {
        patientData.gender = formData.gender;
      }
      if (formData.date_of_birth) {
        patientData.date_of_birth = formData.date_of_birth;
      }
      if (formData.email) {
        patientData.email = formData.email.trim();
      }
      if (formData.phone) {
        patientData.phone = formData.phone.trim();
      }
      if (formData.medical_history) {
        patientData.medical_history = formData.medical_history.trim();
      }
      
      // Add clinical data fields
      if (formData.smoking_status) {
        patientData.smoking_status = formData.smoking_status;
      }
      if (formData.pack_years) {
        patientData.pack_years = parseFloat(formData.pack_years);
      }
      if (formData.years_since_quit) {
        patientData.years_since_quit = parseInt(formData.years_since_quit);
      }
      if (formData.symptoms && formData.symptoms.length > 0) {
        patientData.symptoms = formData.symptoms;
      }
      if (formData.family_history_lung_cancer !== undefined) {
        patientData.family_history_lung_cancer = formData.family_history_lung_cancer;
      }

      const newPatient = await patientsAPI.create(patientData);
      setSuccess(`Patient "${newPatient.name}" added successfully!`);
      resetForm();
      // Immediately refresh the patient list to show new patient
      await fetchPatients();
      // Trigger event to notify other components (like UploadPage) to refresh
      console.log('📤 Dispatching patientUpdated event...');
      // Use setTimeout to ensure state updates have completed first
      setTimeout(() => {
        const event = new CustomEvent('patientUpdated', { 
          detail: { patientId: newPatient.id, patientName: newPatient.name },
          bubbles: true 
        });
        window.dispatchEvent(event);
        // Also use localStorage as a cross-tab communication mechanism
        localStorage.setItem('patientsUpdated', Date.now().toString());
        console.log('✅ Event dispatched and localStorage updated');
      }, 100);
      // Trigger a storage event manually (storage events only fire in other tabs/windows)
      window.dispatchEvent(new StorageEvent('storage', { 
        key: 'patientsUpdated', 
        newValue: Date.now().toString() 
      }));
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(''), 3000);
    } catch (err: any) {
      setError(err.message || 'Failed to create patient. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleEdit = (patient: Patient) => {
    setEditingPatient(patient);
    setFormData({
      name: patient.name,
      age: patient.age?.toString() || '',
      gender: patient.gender || '',
      date_of_birth: patient.date_of_birth || '',
      email: patient.email || '',
      phone: patient.phone || '',
      medical_history: patient.medical_history || '',
      smoking_status: patient.smoking_status || '',
      pack_years: patient.pack_years?.toString() || '',
      years_since_quit: patient.years_since_quit?.toString() || '',
      symptoms: patient.symptoms || [],
      family_history_lung_cancer: patient.family_history_lung_cancer || false,
    });
    setIsEditDialogOpen(true);
  };

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingPatient) return;

    setIsSubmitting(true);
    setError('');
    setSuccess('');

    try {
      const updateData: any = {};
      if (formData.name.trim()) updateData.name = formData.name.trim();
      if (formData.age) updateData.age = parseInt(formData.age);
      if (formData.gender) updateData.gender = formData.gender;
      if (formData.date_of_birth) updateData.date_of_birth = formData.date_of_birth;
      if (formData.email) updateData.email = formData.email.trim();
      if (formData.phone) updateData.phone = formData.phone.trim();
      if (formData.medical_history) updateData.medical_history = formData.medical_history.trim();
      
      // Update clinical data fields
      if (formData.smoking_status) updateData.smoking_status = formData.smoking_status;
      if (formData.pack_years) updateData.pack_years = parseFloat(formData.pack_years);
      if (formData.years_since_quit) updateData.years_since_quit = parseInt(formData.years_since_quit);
      if (formData.symptoms && formData.symptoms.length > 0) updateData.symptoms = formData.symptoms;
      if (formData.family_history_lung_cancer !== undefined) updateData.family_history_lung_cancer = formData.family_history_lung_cancer;

      await patientsAPI.update(editingPatient.id, updateData);
      setSuccess('Patient updated successfully!');
      resetForm();
      setIsEditDialogOpen(false);
      await fetchPatients();
      // Trigger event to notify other components (like UploadPage) to refresh
      window.dispatchEvent(new Event('patientUpdated'));
      localStorage.setItem('patientsUpdated', Date.now().toString());
      
      setTimeout(() => setSuccess(''), 3000);
    } catch (err: any) {
      setError(err.message || 'Failed to update patient. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (patientId: number) => {
    if (!confirm('Are you sure you want to delete this patient? This action cannot be undone.')) {
      return;
    }

    try {
      await patientsAPI.delete(patientId);
      setSuccess('Patient deleted successfully!');
      fetchPatients();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err: any) {
      setError(err.message || 'Failed to delete patient. Please try again.');
    }
  };

  // Show access denied for non-admin users
  if (currentUser && !currentUser.is_admin) {
    return (
      <div className="max-w-7xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <AlertCircle className="w-16 h-16 text-amber-600 mx-auto" />
          <h2 className="text-2xl font-bold text-slate-900">Access Restricted</h2>
          <p className="text-slate-600">
            Patient management is only available to administrators.
          </p>
          <Button onClick={() => onNavigate('home')} className="bg-blue-600 hover:bg-blue-700">
            Return to Home
          </Button>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto space-y-8 flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-4">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
          <p className="text-slate-600">Loading patients...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl md:text-4xl font-bold text-slate-900">
          Patient Management
        </h1>
        <p className="text-lg text-slate-600 mt-2">
          Create and manage patient records for CT scan analysis
        </p>
      </div>

      {/* Inline Create Patient Form */}
      <Card>
        <CardHeader>
          <CardTitle>Add New Patient</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCreate} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="name">Patient Name *</Label>
                  <Input
                    id="name"
                    name="name"
                    autoComplete="name"
                    value={formData.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    placeholder="John Doe"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="age">Age</Label>
                  <Input
                    id="age"
                    name="age"
                    type="number"
                    autoComplete="off"
                    value={formData.age}
                    onChange={(e) => handleInputChange('age', e.target.value)}
                    placeholder="45"
                    min="0"
                    max="150"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="gender">Gender</Label>
                  <select
                    id="gender"
                    name="gender"
                    autoComplete="sex"
                    value={formData.gender}
                    onChange={(e) => handleInputChange('gender', e.target.value)}
                    className="w-full p-2 border border-slate-300 rounded-md"
                  >
                    <option value="">Select gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="date_of_birth">Date of Birth</Label>
                  <Input
                    id="date_of_birth"
                    name="date_of_birth"
                    type="date"
                    autoComplete="bday"
                    value={formData.date_of_birth}
                    onChange={(e) => handleInputChange('date_of_birth', e.target.value)}
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    value={formData.email}
                    onChange={(e) => handleInputChange('email', e.target.value)}
                    placeholder="patient@example.com"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="phone">Phone</Label>
                  <Input
                    id="phone"
                    name="phone"
                    type="tel"
                    autoComplete="tel"
                    value={formData.phone}
                    onChange={(e) => handleInputChange('phone', e.target.value)}
                    placeholder="+1234567890"
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="medical_history">Medical History</Label>
                <Textarea
                  id="medical_history"
                  name="medical_history"
                  autoComplete="off"
                  value={formData.medical_history}
                  onChange={(e) => handleInputChange('medical_history', e.target.value)}
                  placeholder="Previous conditions, medications, etc."
                  rows={3}
                />
              </div>

              {/* Clinical Data Section for Multi-Modal AI */}
              <div className="border-t border-slate-200 pt-4 mt-4">
                <h3 className="text-lg font-semibold text-slate-900 mb-4">Clinical Data (for Enhanced AI Analysis)</h3>
                
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="space-y-2">
                    <Label htmlFor="smoking_status">Smoking Status</Label>
                    <select
                      id="smoking_status"
                      name="smoking_status"
                      autoComplete="off"
                      value={formData.smoking_status}
                      onChange={(e) => handleInputChange('smoking_status', e.target.value)}
                      className="w-full p-2 border border-slate-300 rounded-md"
                    >
                      <option value="">Select status</option>
                      <option value="never">Never</option>
                      <option value="former">Former Smoker</option>
                      <option value="current">Current Smoker</option>
                    </select>
                  </div>
                  {formData.smoking_status === 'current' && (
                    <div className="space-y-2">
                      <Label htmlFor="pack_years">Pack-Years</Label>
                      <Input
                        id="pack_years"
                        name="pack_years"
                        type="number"
                        autoComplete="off"
                        value={formData.pack_years}
                        onChange={(e) => handleInputChange('pack_years', e.target.value)}
                        placeholder="e.g., 20 (packs/day × years)"
                        step="0.1"
                        min="0"
                      />
                    </div>
                  )}
                  {formData.smoking_status === 'former' && (
                    <div className="space-y-2">
                      <Label htmlFor="years_since_quit">Years Since Quit</Label>
                      <Input
                        id="years_since_quit"
                        name="years_since_quit"
                        type="number"
                        autoComplete="off"
                        value={formData.years_since_quit}
                        onChange={(e) => handleInputChange('years_since_quit', e.target.value)}
                        placeholder="Years since quitting"
                        min="0"
                      />
                    </div>
                  )}
                </div>

                <div className="space-y-2 mb-4">
                  <p className="text-sm font-medium text-slate-900">Symptoms</p>
                  <div className="grid grid-cols-2 gap-2">
                    {['cough', 'hemoptysis', 'weight_loss', 'chest_pain'].map((symptom) => (
                      <label key={symptom} htmlFor={`symptom-${symptom}`} className="flex items-center space-x-2">
                        <input
                          id={`symptom-${symptom}`}
                          name={`symptom-${symptom}`}
                          type="checkbox"
                          checked={formData.symptoms.includes(symptom)}
                          onChange={(e) => {
                            if (e.target.checked) {
                              setFormData(prev => ({
                                ...prev,
                                symptoms: [...prev.symptoms, symptom]
                              }));
                            } else {
                              setFormData(prev => ({
                                ...prev,
                                symptoms: prev.symptoms.filter(s => s !== symptom)
                              }));
                            }
                          }}
                          className="rounded border-slate-300"
                        />
                        <span className="text-sm capitalize">{symptom.replace('_', ' ')}</span>
                      </label>
                    ))}
                  </div>
                </div>

                <div className="space-y-2">
                  <label htmlFor="family_history_lung_cancer" className="flex items-center space-x-2">
                    <input
                      id="family_history_lung_cancer"
                      name="family_history_lung_cancer"
                      type="checkbox"
                      checked={formData.family_history_lung_cancer}
                      onChange={(e) => setFormData(prev => ({
                        ...prev,
                        family_history_lung_cancer: e.target.checked
                      }))}
                      className="rounded border-slate-300"
                    />
                    <span className="text-sm">Family history of lung cancer</span>
                  </label>
                </div>
              </div>

            <div className="flex justify-end space-x-3 pt-4">
              <Button
                type="button"
                variant="outline"
                onClick={resetForm}
                disabled={isSubmitting}
              >
                Clear Form
              </Button>
              <Button type="submit" disabled={isSubmitting} className="bg-blue-600 hover:bg-blue-700">
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Creating...
                  </>
                ) : (
                  <>
                    <Plus className="w-4 h-4 mr-2" />
                    Add Patient
                  </>
                )}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {/* Success/Error Messages - shown below form */}
      {success && !isEditDialogOpen && (
        <Alert className="border-green-200 bg-green-50">
          <CheckCircle className="h-4 w-4 text-green-600" />
          <AlertDescription className="text-green-800">{success}</AlertDescription>
        </Alert>
      )}
      {error && !isEditDialogOpen && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Patients Table */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Users className="w-5 h-5 text-blue-600" />
            <span>All Patients ({patients.length})</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {patients.length === 0 ? (
            <div className="text-center py-12">
              <Users className="w-16 h-16 text-slate-300 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-slate-900 mb-2">No patients yet</h3>
              <p className="text-slate-600 mb-4">Create your first patient to get started.</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Age</TableHead>
                  <TableHead>Gender</TableHead>
                  <TableHead>Contact</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead>Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {patients.map((patient) => (
                  <TableRow key={patient.id}>
                    <TableCell className="font-medium">{patient.name}</TableCell>
                    <TableCell>{patient.age || 'N/A'}</TableCell>
                    <TableCell>
                      <Badge variant="secondary">{patient.gender || 'N/A'}</Badge>
                    </TableCell>
                    <TableCell>
                      <div className="space-y-1">
                        {patient.email && (
                          <div className="flex items-center space-x-1 text-sm">
                            <Mail className="w-3 h-3 text-slate-400" />
                            <span className="text-slate-600">{patient.email}</span>
                          </div>
                        )}
                        {patient.phone && (
                          <div className="flex items-center space-x-1 text-sm">
                            <Phone className="w-3 h-3 text-slate-400" />
                            <span className="text-slate-600">{patient.phone}</span>
                          </div>
                        )}
                        {!patient.email && !patient.phone && <span className="text-slate-400 text-sm">No contact info</span>}
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center space-x-1 text-sm text-slate-600">
                        <Calendar className="w-3 h-3" />
                        <span>{new Date(patient.created_at).toLocaleDateString()}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="flex space-x-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleEdit(patient)}
                        >
                          <Edit className="w-3 h-3 mr-1" />
                          Edit
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleDelete(patient.id)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        >
                          <Trash2 className="w-3 h-3 mr-1" />
                          Delete
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Edit Dialog */}
      <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Edit Patient</DialogTitle>
            <DialogDescription>
              Update patient information.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleUpdate} className="space-y-4">
            {error && (
              <Alert variant="destructive">
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
            {success && (
              <Alert className="border-green-200 bg-green-50">
                <CheckCircle className="h-4 w-4 text-green-600" />
                <AlertDescription className="text-green-800">{success}</AlertDescription>
              </Alert>
            )}
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="edit-name">Patient Name *</Label>
                <Input
                  id="edit-name"
                  name="name"
                  autoComplete="name"
                  value={formData.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  placeholder="John Doe"
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="edit-age">Age</Label>
                <Input
                  id="edit-age"
                  name="age"
                  type="number"
                  autoComplete="off"
                  value={formData.age}
                  onChange={(e) => handleInputChange('age', e.target.value)}
                  placeholder="45"
                  min="0"
                  max="150"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="edit-gender">Gender</Label>
                <select
                  id="edit-gender"
                  name="gender"
                  autoComplete="sex"
                  value={formData.gender}
                  onChange={(e) => handleInputChange('gender', e.target.value)}
                  className="w-full p-2 border border-slate-300 rounded-md"
                >
                  <option value="">Select gender</option>
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="edit-date_of_birth">Date of Birth</Label>
                <Input
                  id="edit-date_of_birth"
                  name="date_of_birth"
                  type="date"
                  autoComplete="bday"
                  value={formData.date_of_birth}
                  onChange={(e) => handleInputChange('date_of_birth', e.target.value)}
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="edit-email">Email</Label>
                <Input
                  id="edit-email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  value={formData.email}
                  onChange={(e) => handleInputChange('email', e.target.value)}
                  placeholder="patient@example.com"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="edit-phone">Phone</Label>
                <Input
                  id="edit-phone"
                  name="phone"
                  type="tel"
                  autoComplete="tel"
                  value={formData.phone}
                  onChange={(e) => handleInputChange('phone', e.target.value)}
                  placeholder="+1234567890"
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="edit-medical_history">Medical History</Label>
              <Textarea
                id="edit-medical_history"
                name="medical_history"
                autoComplete="off"
                value={formData.medical_history}
                onChange={(e) => handleInputChange('medical_history', e.target.value)}
                placeholder="Previous conditions, medications, etc."
                rows={3}
              />
            </div>

            {/* Clinical Data Section for Multi-Modal AI */}
            <div className="border-t border-slate-200 pt-4 mt-4">
              <h3 className="text-lg font-semibold text-slate-900 mb-4">Clinical Data (for Enhanced AI Analysis)</h3>
              
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div className="space-y-2">
                  <Label htmlFor="edit-smoking_status">Smoking Status</Label>
                  <select
                    id="edit-smoking_status"
                    name="smoking_status"
                    autoComplete="off"
                    value={formData.smoking_status}
                    onChange={(e) => handleInputChange('smoking_status', e.target.value)}
                    className="w-full p-2 border border-slate-300 rounded-md"
                  >
                    <option value="">Select status</option>
                    <option value="never">Never</option>
                    <option value="former">Former Smoker</option>
                    <option value="current">Current Smoker</option>
                  </select>
                </div>
                {formData.smoking_status === 'current' && (
                  <div className="space-y-2">
                    <Label htmlFor="edit-pack_years">Pack-Years</Label>
                    <Input
                      id="edit-pack_years"
                      name="pack_years"
                      type="number"
                      autoComplete="off"
                      value={formData.pack_years}
                      onChange={(e) => handleInputChange('pack_years', e.target.value)}
                      placeholder="e.g., 20 (packs/day × years)"
                      step="0.1"
                      min="0"
                    />
                  </div>
                )}
                {formData.smoking_status === 'former' && (
                  <div className="space-y-2">
                    <Label htmlFor="edit-years_since_quit">Years Since Quit</Label>
                    <Input
                      id="edit-years_since_quit"
                      name="years_since_quit"
                      type="number"
                      autoComplete="off"
                      value={formData.years_since_quit}
                      onChange={(e) => handleInputChange('years_since_quit', e.target.value)}
                      placeholder="Years since quitting"
                      min="0"
                    />
                  </div>
                )}
              </div>

              <div className="space-y-2 mb-4">
                <p className="text-sm font-medium text-slate-900">Symptoms</p>
                <div className="grid grid-cols-2 gap-2">
                  {['cough', 'hemoptysis', 'weight_loss', 'chest_pain'].map((symptom) => (
                    <label key={symptom} htmlFor={`edit-symptom-${symptom}`} className="flex items-center space-x-2">
                      <input
                        id={`edit-symptom-${symptom}`}
                        name={`edit-symptom-${symptom}`}
                        type="checkbox"
                        checked={formData.symptoms.includes(symptom)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setFormData(prev => ({
                              ...prev,
                              symptoms: [...prev.symptoms, symptom]
                            }));
                          } else {
                            setFormData(prev => ({
                              ...prev,
                              symptoms: prev.symptoms.filter(s => s !== symptom)
                            }));
                          }
                        }}
                        className="rounded border-slate-300"
                      />
                      <span className="text-sm capitalize">{symptom.replace('_', ' ')}</span>
                    </label>
                  ))}
                </div>
              </div>

              <div className="space-y-2">
                <label htmlFor="edit-family_history_lung_cancer" className="flex items-center space-x-2">
                  <input
                    id="edit-family_history_lung_cancer"
                    name="edit-family_history_lung_cancer"
                    type="checkbox"
                    checked={formData.family_history_lung_cancer}
                    onChange={(e) => setFormData(prev => ({
                      ...prev,
                      family_history_lung_cancer: e.target.checked
                    }))}
                    className="rounded border-slate-300"
                  />
                  <span className="text-sm">Family history of lung cancer</span>
                </label>
              </div>
            </div>

            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => {
                  setIsEditDialogOpen(false);
                  resetForm();
                }}
                disabled={isSubmitting}
              >
                Cancel
              </Button>
              <Button type="submit" disabled={isSubmitting} className="bg-blue-600 hover:bg-blue-700">
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Updating...
                  </>
                ) : (
                  'Update Patient'
                )}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}

