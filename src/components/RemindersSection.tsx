import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Alert, AlertDescription } from './ui/alert';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from './ui/dialog';
import { Textarea } from './ui/textarea';
import { Label } from './ui/label';
import { remindersAPI, HighRiskPatient, SendReminderResponse } from '../services/api';
import { 
  MessageSquare, 
  Phone, 
  Send, 
  Users, 
  AlertCircle, 
  CheckCircle, 
  Loader2,
  Mail,
  Calendar,
  AlertTriangle,
  Clock
} from 'lucide-react';

interface RemindersSectionProps {
  onNavigate?: (page: string) => void;
}

export function RemindersSection({ onNavigate }: RemindersSectionProps) {
  const [highRiskPatients, setHighRiskPatients] = useState<HighRiskPatient[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [selectedPatient, setSelectedPatient] = useState<HighRiskPatient | null>(null);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [customMessage, setCustomMessage] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [selectedPatientIds, setSelectedPatientIds] = useState<Set<number>>(new Set());
  const [isBulkSending, setIsBulkSending] = useState(false);

  useEffect(() => {
    fetchHighRiskPatients();
  }, []);

  const fetchHighRiskPatients = async () => {
    setIsLoading(true);
    setError('');
    try {
      const patients = await remindersAPI.getHighRiskPatients(6);
      setHighRiskPatients(patients);
    } catch (err: any) {
      setError(err.message || 'Failed to load high-risk patients');
      console.error('Error fetching high-risk patients:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendReminder = async (patient: HighRiskPatient, useCustom: boolean = false) => {
    setIsSending(true);
    setError('');
    setSuccess('');
    
    try {
      const result = await remindersAPI.sendReminder(
        patient.patient_id,
        useCustom ? customMessage : undefined,
        'routine_screening'
      );
      
      if (result.success) {
        setSuccess(`Reminder sent successfully to ${patient.patient_name}`);
        setIsDialogOpen(false);
        setCustomMessage('');
        // Refresh list
        setTimeout(() => fetchHighRiskPatients(), 1000);
      } else {
        setError(result.message || 'Failed to send reminder');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to send reminder');
    } finally {
      setIsSending(false);
    }
  };

  const handleBulkSend = async () => {
    if (selectedPatientIds.size === 0) {
      setError('Please select at least one patient');
      return;
    }

    setIsBulkSending(true);
    setError('');
    setSuccess('');

    try {
      const patientIds = Array.from(selectedPatientIds);
      const result = await remindersAPI.sendBulkReminders(patientIds, 'routine_screening');
      
      if (result.successful > 0) {
        setSuccess(`Successfully sent ${result.successful} reminder(s). ${result.failed > 0 ? `${result.failed} failed.` : ''}`);
        setSelectedPatientIds(new Set());
        setTimeout(() => fetchHighRiskPatients(), 1000);
      } else {
        setError('Failed to send reminders. Please check SMS configuration.');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to send bulk reminders');
    } finally {
      setIsBulkSending(false);
    }
  };

  const togglePatientSelection = (patientId: number) => {
    const newSelection = new Set(selectedPatientIds);
    if (newSelection.has(patientId)) {
      newSelection.delete(patientId);
    } else {
      newSelection.add(patientId);
    }
    setSelectedPatientIds(newSelection);
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'No scans yet';
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
    } catch {
      return dateString;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 flex items-center space-x-2">
            <MessageSquare className="w-6 h-6 text-blue-600" />
            <span>Patient Reminders</span>
          </h2>
          <p className="text-slate-600 mt-1">
            Send SMS reminders to high-risk patients who tested normal and need routine screening
          </p>
        </div>
        <div className="flex space-x-3">
          {selectedPatientIds.size > 0 && (
            <Button
              onClick={handleBulkSend}
              disabled={isBulkSending}
              className="bg-blue-600 hover:bg-blue-700"
            >
              {isBulkSending ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Sending...
                </>
              ) : (
                <>
                  <Send className="w-4 h-4 mr-2" />
                  Send to {selectedPatientIds.size} Selected
                </>
              )}
            </Button>
          )}
          <Button
            variant="outline"
            onClick={fetchHighRiskPatients}
            disabled={isLoading}
          >
            <Loader2 className={`w-4 h-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {success && (
        <Alert className="bg-green-50 border-green-200">
          <CheckCircle className="h-4 w-4 text-green-600" />
          <AlertDescription className="text-green-800">{success}</AlertDescription>
        </Alert>
      )}

      {isLoading ? (
        <Card>
          <CardContent className="p-12 text-center">
            <Loader2 className="w-8 h-8 animate-spin text-blue-600 mx-auto mb-4" />
            <p className="text-slate-600">Loading high-risk patients...</p>
          </CardContent>
        </Card>
      ) : highRiskPatients.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <Users className="w-12 h-12 text-slate-400 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-slate-900 mb-2">No High-Risk Patients Found</h3>
            <p className="text-slate-600">
              All high-risk patients are up-to-date with their screenings.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {highRiskPatients.map((patient) => (
            <Card key={patient.patient_id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-3">
                      <input
                        type="checkbox"
                        checked={selectedPatientIds.has(patient.patient_id)}
                        onChange={() => togglePatientSelection(patient.patient_id)}
                        className="w-5 h-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                      />
                      <h3 className="text-lg font-semibold text-slate-900">{patient.patient_name}</h3>
                      {patient.age && (
                        <Badge variant="outline" className="text-slate-600">
                          Age {patient.age}
                        </Badge>
                      )}
                    </div>

                    <div className="grid md:grid-cols-2 gap-4 mb-4">
                      <div className="space-y-2">
                        {patient.phone && (
                          <div className="flex items-center space-x-2 text-sm text-slate-600">
                            <Phone className="w-4 h-4" />
                            <span>{patient.phone}</span>
                          </div>
                        )}
                        {patient.email && (
                          <div className="flex items-center space-x-2 text-sm text-slate-600">
                            <Mail className="w-4 h-4" />
                            <span>{patient.email}</span>
                          </div>
                        )}
                        {patient.last_scan_date && (
                          <div className="flex items-center space-x-2 text-sm text-slate-600">
                            <Calendar className="w-4 h-4" />
                            <span>Last scan: {formatDate(patient.last_scan_date)}</span>
                            {patient.months_since_last_scan && (
                              <span className="text-amber-600 font-medium">
                                ({patient.months_since_last_scan} months ago)
                              </span>
                            )}
                          </div>
                        )}
                      </div>

                      <div className="space-y-2">
                        {patient.last_scan_prediction && (
                          <div className="flex items-center space-x-2">
                            <Badge
                              variant={patient.last_scan_prediction.toLowerCase() === 'normal' ? 'outline' : 'destructive'}
                              className={
                                patient.last_scan_prediction.toLowerCase() === 'normal'
                                  ? 'border-green-500 text-green-700'
                                  : ''
                              }
                            >
                              {patient.last_scan_prediction}
                            </Badge>
                            {patient.last_scan_confidence && (
                              <span className="text-sm text-slate-600">
                                {(patient.last_scan_confidence * 100).toFixed(1)}% confidence
                              </span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="space-y-2">
                      <div className="flex items-start space-x-2">
                        <AlertTriangle className="w-4 h-4 text-amber-600 mt-0.5 flex-shrink-0" />
                        <div>
                          <p className="text-sm font-medium text-slate-900">Risk Factors:</p>
                          <div className="flex flex-wrap gap-2 mt-1">
                            {patient.risk_factors.map((factor, idx) => (
                              <Badge key={idx} variant="outline" className="bg-amber-50 border-amber-200 text-amber-800">
                                {factor}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      </div>
                      <p className="text-sm text-slate-600 mt-2">
                        <Clock className="w-4 h-4 inline mr-1" />
                        {patient.reason}
                      </p>
                    </div>
                  </div>

                  <div className="ml-4 flex flex-col space-y-2">
                    {patient.phone ? (
                      <Button
                        size="sm"
                        onClick={() => {
                          setSelectedPatient(patient);
                          setIsDialogOpen(true);
                        }}
                        className="bg-blue-600 hover:bg-blue-700"
                      >
                        <Send className="w-4 h-4 mr-2" />
                        Send Reminder
                      </Button>
                    ) : (
                      <Button size="sm" variant="outline" disabled>
                        <Phone className="w-4 h-4 mr-2" />
                        No Phone
                      </Button>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Send Reminder Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Send Reminder to {selectedPatient?.patient_name}</DialogTitle>
            <DialogDescription>
              Send an SMS reminder for routine screening. You can use the default message or customize it.
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            <div>
              <Label htmlFor="custom-message">Message (Optional - leave empty for default)</Label>
              <Textarea
                id="custom-message"
                value={customMessage}
                onChange={(e) => setCustomMessage(e.target.value)}
                placeholder="Enter custom message or leave empty to use default template..."
                rows={6}
                className="mt-1"
              />
              <p className="text-xs text-slate-500 mt-1">
                If left empty, a standard routine screening reminder will be sent.
              </p>
            </div>

            {selectedPatient && (
              <div className="bg-blue-50 rounded-lg p-4">
                <p className="text-sm font-medium text-blue-900 mb-2">Patient Information:</p>
                <div className="text-sm text-blue-800 space-y-1">
                  <p>Name: {selectedPatient.patient_name}</p>
                  {selectedPatient.phone && <p>Phone: {selectedPatient.phone}</p>}
                  {selectedPatient.last_scan_date && (
                    <p>Last scan: {formatDate(selectedPatient.last_scan_date)}</p>
                  )}
                </div>
              </div>
            )}
          </div>

          <DialogFooter>
            <Button variant="outline" onClick={() => setIsDialogOpen(false)}>
              Cancel
            </Button>
            <Button
              onClick={() => selectedPatient && handleSendReminder(selectedPatient, !!customMessage)}
              disabled={isSending}
              className="bg-blue-600 hover:bg-blue-700"
            >
              {isSending ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Sending...
                </>
              ) : (
                <>
                  <Send className="w-4 h-4 mr-2" />
                  Send Reminder
                </>
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}

