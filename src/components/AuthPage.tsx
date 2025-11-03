import React, { useState } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Alert, AlertDescription } from './ui/alert';
import { ImageWithFallback } from './figma/ImageWithFallback';
import { 
  Stethoscope, 
  User, 
  Lock, 
  Mail, 
  Phone,
  AlertCircle,
  CheckCircle,
  LogIn,
  UserPlus,
  Eye,
  EyeOff,
  Heart,
  Users,
  Globe
} from 'lucide-react';

interface AuthPageProps {
  onLogin: (patientData: any) => void;
}

export function AuthPage({ onLogin }: AuthPageProps) {
  const [activeTab, setActiveTab] = useState('login');
  const [formData, setFormData] = useState({
    doctorId: '',
    password: '',
    confirmPassword: '',
    email: '',
    phone: '',
    firstName: '',
    lastName: '',
    specialty: 'General Practice'
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  // Mock doctor database for demonstration
  const mockDoctors = [
    {
      doctorId: 'DR-2024-001',
      password: 'doctor123',
      firstName: 'Dr. Maria',
      lastName: 'Santos',
      email: 'maria.santos@healthcenter.org',
      phone: '+234-801-234-5678',
      specialty: 'General Practice',
      location: 'Rural Health Center, Nigeria'
    },
    {
      doctorId: 'DR-2024-002',
      password: 'radiologist123',
      firstName: 'Dr. James',
      lastName: 'Ochieng',
      email: 'james.ochieng@clinic.org',
      phone: '+254-722-123-456',
      specialty: 'Radiologist',
      location: 'Community Clinic, Kenya'
    },
    {
      doctorId: 'DR-2024-003',
      password: 'gp123',
      firstName: 'Dr. Fatima',
      lastName: 'Al-Rashid',
      email: 'fatima.rashid@health.org',
      phone: '+20-100-123-4567',
      specialty: 'General Practice',
      location: 'District Hospital, Egypt'
    }
  ];

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    setError('');
    setSuccess('');
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    // Input validation
    if (!formData.doctorId.trim()) {
      setError('Doctor ID is required.');
      setIsLoading(false);
      return;
    }

    if (!formData.password) {
      setError('Password is required.');
      setIsLoading(false);
      return;
    }

    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Validate doctor credentials
    const doctor = mockDoctors.find(d => 
      d.doctorId === formData.doctorId && 
      d.password === formData.password
    );

    if (doctor) {
      onLogin(doctor);
    } else {
      setError('Invalid Doctor ID or Password. Please check your credentials and try again.');
    }

    setIsLoading(false);
  };

  const handleSignUp = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    // Basic validation
    if (!formData.firstName.trim() || !formData.lastName.trim() || !formData.email.trim() || !formData.password) {
      setError('Please fill in all required fields.');
      setIsLoading(false);
      return;
    }

    // Email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(formData.email)) {
      setError('Please enter a valid email address.');
      setIsLoading(false);
      return;
    }

    // Simple password validation
    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters long.');
      setIsLoading(false);
      return;
    }

    // Confirm password validation
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match.');
      setIsLoading(false);
      return;
    }

    // Check if email already exists
    const existingDoctor = mockDoctors.find(d => d.email.toLowerCase() === formData.email.toLowerCase());
    if (existingDoctor) {
      setError('An account with this email already exists. Please try logging in instead.');
      setIsLoading(false);
      return;
    }

    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, 1500));

    // Generate new doctor ID
    const newDoctorId = `DR-2024-${String(Date.now()).slice(-3)}`;
    
    const newDoctor = {
      doctorId: newDoctorId,
      firstName: formData.firstName,
      lastName: formData.lastName,
      email: formData.email,
      phone: formData.phone,
      password: formData.password,
      specialty: formData.specialty,
      location: 'To be updated'
    };

    // Add to mock database (in a real app, this would be an API call)
    mockDoctors.push(newDoctor);

    setSuccess(`Welcome to LungScan AI! Your Doctor ID is: ${newDoctorId}. Please save this ID for future logins.`);
    
    // Reset form after successful signup
    setTimeout(() => {
      setFormData({
        doctorId: newDoctorId,
        password: '',
        confirmPassword: '',
        email: '',
        phone: '',
        firstName: '',
        lastName: '',
        specialty: 'General Practice'
      });
      setActiveTab('login');
      setSuccess('');
    }, 3000);
    
    setIsLoading(false);
  };

  const demoGPLogin = () => {
    setFormData({
      ...formData,
      doctorId: 'DR-2024-001',
      password: 'doctor123'
    });
  };

  const demoRadiologistLogin = () => {
    setFormData({
      ...formData,
      doctorId: 'DR-2024-002',
      password: 'radiologist123'
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-slate-100 flex items-center justify-center p-4">
      <div className="max-w-4xl w-full grid md:grid-cols-2 gap-8 items-center">
        {/* Left Side - Branding */}
        <div className="space-y-8 text-center md:text-left">
          <div className="space-y-4">
            <div className="flex items-center justify-center md:justify-start space-x-3">
              <div className="w-12 h-12 bg-blue-600 rounded-lg flex items-center justify-center">
                <Stethoscope className="w-6 h-6 text-white" />
              </div>
              <span className="text-3xl font-bold text-slate-900">LungScan AI</span>
            </div>
            
            <h1 className="text-4xl md:text-5xl font-bold text-slate-900 leading-tight">
              Early Lung Cancer
              <span className="text-blue-600"> Detection</span>
            </h1>
            
            <p className="text-lg text-slate-600 max-w-md mx-auto md:mx-0">
              AI-powered tool designed to help doctors in rural and underserved areas 
              detect lung cancer early through chest scan analysis.
            </p>
          </div>

          {/* Feature Cards */}
          <div className="grid grid-cols-3 gap-4 hidden md:grid">
            <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
              <Heart className="w-8 h-8 text-red-500 mb-2" />
              <h4 className="font-semibold text-slate-900 text-sm">Early Detection</h4>
              <p className="text-xs text-slate-600 mt-1">Save lives through early screening</p>
            </div>
            <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
              <Users className="w-8 h-8 text-green-600 mb-2" />
              <h4 className="font-semibold text-slate-900 text-sm">For All Doctors</h4>
              <p className="text-xs text-slate-600 mt-1">No specialized training needed</p>
            </div>
            <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
              <Globe className="w-8 h-8 text-blue-600 mb-2" />
              <h4 className="font-semibold text-slate-900 text-sm">Rural Focused</h4>
              <p className="text-xs text-slate-600 mt-1">Works in low-resource settings</p>
            </div>
          </div>

          {/* Hero Image */}
          <div className="hidden md:block">
            <div className="rounded-xl overflow-hidden shadow-lg">
              <ImageWithFallback
                src="https://images.unsplash.com/photo-1758206523830-a5b8afb372a6?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxtZWRpY2FsJTIwdGVjaG5vbG9neSUyMENUJTIwc2NhbnxlbnwxfHx8fDE3NTkyMjE1MzF8MA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
                alt="Medical Technology"
                className="w-full h-64 object-cover"
              />
            </div>
          </div>

          {/* Mission Statement */}
          <div className="bg-blue-50 rounded-lg p-6 text-left">
            <div className="flex items-start space-x-4">
              <div className="bg-blue-600 rounded-lg p-2 flex-shrink-0">
                <Heart className="w-5 h-5 text-white" />
              </div>
              <div>
                <h4 className="font-semibold text-blue-900 mb-2">Our Mission</h4>
                <p className="text-sm text-blue-700">
                  Bringing advanced lung cancer detection to doctors in marginalized communities 
                  worldwide. Simple, accessible AI that helps save lives through early detection 
                  when specialist resources are limited.
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Right Side - Authentication */}
        <Card className="w-full max-w-md mx-auto shadow-xl">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl">Doctor Access</CardTitle>
            <p className="text-slate-600">Sign in to access the AI detection tool</p>
          </CardHeader>
          <CardContent>
            <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="login" className="flex items-center space-x-2">
                  <LogIn className="w-4 h-4" />
                  <span>Sign In</span>
                </TabsTrigger>
                <TabsTrigger value="signup" className="flex items-center space-x-2">
                  <UserPlus className="w-4 h-4" />
                  <span>Sign Up</span>
                </TabsTrigger>
              </TabsList>

              {/* Login Tab */}
              <TabsContent value="login" className="space-y-6">
                <form onSubmit={handleLogin} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="doctorId">Doctor ID</Label>
                    <div className="relative">
                      <User className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <Input
                        id="doctorId"
                        placeholder="DR-2024-XXX"
                        value={formData.doctorId}
                        onChange={(e) => handleInputChange('doctorId', e.target.value)}
                        className="pl-10"
                        required
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="password">Password</Label>
                    <div className="relative">
                      <Lock className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <Input
                        id="password"
                        type={showPassword ? 'text' : 'password'}
                        placeholder="Enter your password"
                        value={formData.password}
                        onChange={(e) => handleInputChange('password', e.target.value)}
                        className="pl-10 pr-10"
                        required
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-3 text-slate-400 hover:text-slate-600"
                      >
                        {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>

                  {error && (
                    <Alert variant="destructive">
                      <AlertCircle className="h-4 w-4" />
                      <AlertDescription>{error}</AlertDescription>
                    </Alert>
                  )}

                  <Button 
                    type="submit" 
                    className="w-full bg-blue-600 hover:bg-blue-700"
                    disabled={isLoading}
                  >
                    {isLoading ? 'Signing In...' : 'Sign In'}
                  </Button>
                </form>

                <div className="relative">
                  <div className="absolute inset-0 flex items-center">
                    <div className="w-full border-t border-slate-300" />
                  </div>
                  <div className="relative flex justify-center text-xs uppercase">
                    <span className="bg-white px-2 text-slate-500">Try Demo</span>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <Button 
                    variant="outline" 
                    onClick={demoGPLogin}
                    className="text-xs"
                  >
                    General Doctor
                  </Button>
                  <Button 
                    variant="outline" 
                    onClick={demoRadiologistLogin}
                    className="text-xs"
                  >
                    Radiologist
                  </Button>
                </div>
                
                <div className="bg-slate-50 rounded-lg p-3 text-xs text-slate-600">
                  <p className="font-medium mb-1">Demo Accounts:</p>
                  <p>GP: DR-2024-001 / doctor123</p>
                  <p>Radiologist: DR-2024-002 / radiologist123</p>
                </div>
              </TabsContent>

              {/* Sign Up Tab */}
              <TabsContent value="signup" className="space-y-6">
                <form onSubmit={handleSignUp} className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="firstName">First Name *</Label>
                      <Input
                        id="firstName"
                        placeholder="Dr. Maria"
                        value={formData.firstName}
                        onChange={(e) => handleInputChange('firstName', e.target.value)}
                        required
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="lastName">Last Name *</Label>
                      <Input
                        id="lastName"
                        placeholder="Santos"
                        value={formData.lastName}
                        onChange={(e) => handleInputChange('lastName', e.target.value)}
                        required
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="specialty">Specialty *</Label>
                    <select
                      id="specialty"
                      value={formData.specialty}
                      onChange={(e) => handleInputChange('specialty', e.target.value)}
                      className="w-full p-2 border border-slate-300 rounded-md"
                      required
                    >
                      <option value="General Practice">General Practice</option>
                      <option value="Radiologist">Radiologist</option>
                      <option value="Internal Medicine">Internal Medicine</option>
                      <option value="Family Medicine">Family Medicine</option>
                      <option value="Emergency Medicine">Emergency Medicine</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="email">Email Address *</Label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <Input
                        id="email"
                        type="email"
                        placeholder="doctor@healthcenter.org"
                        value={formData.email}
                        onChange={(e) => handleInputChange('email', e.target.value)}
                        className="pl-10"
                        required
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="phone">Phone Number (Optional)</Label>
                    <div className="relative">
                      <Phone className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <Input
                        id="phone"
                        type="tel"
                        placeholder="+234-801-234-5678"
                        value={formData.phone}
                        onChange={(e) => handleInputChange('phone', e.target.value)}
                        className="pl-10"
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="signupPassword">Password *</Label>
                    <div className="relative">
                      <Lock className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <Input
                        id="signupPassword"
                        type={showPassword ? 'text' : 'password'}
                        placeholder="Create a password (min 6 characters)"
                        value={formData.password}
                        onChange={(e) => handleInputChange('password', e.target.value)}
                        className="pl-10 pr-10"
                        required
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-3 text-slate-400 hover:text-slate-600"
                      >
                        {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="confirmPassword">Confirm Password *</Label>
                    <div className="relative">
                      <Lock className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                      <Input
                        id="confirmPassword"
                        type={showConfirmPassword ? 'text' : 'password'}
                        placeholder="Confirm your password"
                        value={formData.confirmPassword}
                        onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
                        className="pl-10 pr-10"
                        required
                      />
                      <button
                        type="button"
                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        className="absolute right-3 top-3 text-slate-400 hover:text-slate-600"
                      >
                        {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>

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

                  <Button 
                    type="submit" 
                    className="w-full bg-green-600 hover:bg-green-700"
                    disabled={isLoading}
                  >
                    {isLoading ? 'Creating Account...' : 'Join LungScan AI'}
                  </Button>
                </form>

                <div className="bg-blue-50 rounded-lg p-4 text-xs text-slate-700">
                  <p className="font-medium mb-2 text-blue-900">Simple & Accessible:</p>
                  <ul className="space-y-1 text-blue-700">
                    <li>• Free access for healthcare workers</li>
                    <li>• No complex setup required</li>
                    <li>• Works on basic computers and tablets</li>
                    <li>• Your Doctor ID will be generated automatically</li>
                  </ul>
                </div>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}