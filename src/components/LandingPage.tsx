import React from 'react';
import { Button } from './ui/button';
import { Card, CardContent } from './ui/card';
import { ImageWithFallback } from './figma/ImageWithFallback';
import { Upload, Play, Shield, Brain, Users, BarChart3 } from 'lucide-react';

interface LandingPageProps {
  onNavigate: (page: string) => void;
}

export function LandingPage({ onNavigate }: LandingPageProps) {
  return (
    <div className="space-y-16">
      {/* Hero Section */}
      <section className="text-center space-y-8">
        <div className="max-w-4xl mx-auto space-y-6">
          <h1 className="text-4xl md:text-6xl font-bold text-slate-900">
            Empowering Early Lung Cancer Detection
            <span className="text-blue-600"> Through Explainable AI</span>
          </h1>
          <p className="text-xl text-slate-600 max-w-2xl mx-auto">
            Advanced AI-powered analysis of CT scans with transparent, explainable results
            that healthcare professionals can trust and understand.
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
          <Button 
            size="lg" 
            onClick={() => onNavigate('upload')}
            className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3"
          >
            <Upload className="w-5 h-5 mr-2" />
            Upload Scan
          </Button>
          <Button 
            variant="outline" 
            size="lg"
            onClick={() => onNavigate('results')}
            className="border-blue-600 text-blue-600 hover:bg-blue-50 px-8 py-3"
          >
            <Play className="w-5 h-5 mr-2" />
            View Demo
          </Button>
        </div>

        {/* Hero Image */}
        <div className="max-w-4xl mx-auto mt-12">
          <div className="relative rounded-2xl overflow-hidden shadow-2xl">
            <ImageWithFallback
              src="https://images.unsplash.com/photo-1758206523830-a5b8afb372a6?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxtZWRpY2FsJTIwdGVjaG5vbG9neSUyMENUJTIwc2NhbnxlbnwxfHx8fDE3NTkyMjE1MzF8MA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
              alt="Medical CT Scan Technology"
              className="w-full h-64 md:h-96 object-cover"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-blue-900/20 to-transparent"></div>
          </div>
        </div>
      </section>

      {/* About Section */}
      <section className="max-w-6xl mx-auto">
        <div className="text-center space-y-6 mb-12">
          <h2 className="text-3xl md:text-4xl font-bold text-slate-900">
            Why Choose LungScan AI?
          </h2>
          <p className="text-lg text-slate-600 max-w-3xl mx-auto">
            Our platform combines cutting-edge AI models with explainable insights,
            giving healthcare professionals the confidence they need for critical decisions.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <Card className="text-center p-6 border-0 shadow-lg hover:shadow-xl transition-shadow">
            <CardContent className="space-y-4">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto">
                <Brain className="w-8 h-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900">Explainable AI</h3>
              <p className="text-slate-600">
                Understand exactly how our AI reaches its conclusions with visual explanations
                including Grad-CAM and attention maps.
              </p>
            </CardContent>
          </Card>

          <Card className="text-center p-6 border-0 shadow-lg hover:shadow-xl transition-shadow">
            <CardContent className="space-y-4">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto">
                <Shield className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900">Clinically Validated</h3>
              <p className="text-slate-600">
                Our models are trained on diverse datasets and validated by medical professionals
                to ensure reliable performance.
              </p>
            </CardContent>
          </Card>

          <Card className="text-center p-6 border-0 shadow-lg hover:shadow-xl transition-shadow">
            <CardContent className="space-y-4">
              <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto">
                <BarChart3 className="w-8 h-8 text-purple-600" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900">Performance Tracking</h3>
              <p className="text-slate-600">
                Monitor model performance with detailed metrics and analytics to ensure
                consistent, high-quality results.
              </p>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Features Overview */}
      <section className="bg-white rounded-2xl p-8 md:p-12 shadow-lg">
        <div className="grid md:grid-cols-2 gap-12 items-center">
          <div className="space-y-6">
            <h2 className="text-3xl font-bold text-slate-900">
              Advanced AI Models at Your Fingertips
            </h2>
            <p className="text-lg text-slate-600">
              Choose from multiple state-of-the-art AI architectures including ResNet, EfficientNet,
              and Vision Transformers. Compare results side-by-side to make informed decisions.
            </p>
            <ul className="space-y-3">
              <li className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-blue-600 rounded-full"></div>
                <span className="text-slate-700">Multiple AI model architectures</span>
              </li>
              <li className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-blue-600 rounded-full"></div>
                <span className="text-slate-700">Side-by-side model comparison</span>
              </li>
              <li className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-blue-600 rounded-full"></div>
                <span className="text-slate-700">Comprehensive evaluation metrics</span>
              </li>
              <li className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-blue-600 rounded-full"></div>
                <span className="text-slate-700">Professional diagnostic reports</span>
              </li>
            </ul>
          </div>
          <div className="rounded-xl overflow-hidden shadow-lg">
            <ImageWithFallback
              src="https://images.unsplash.com/photo-1682365114794-14b870355d21?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxtZWRpY2FsJTIwQUklMjBkYXNoYm9hcmR8ZW58MXx8fHwxNzU5MjIxNTM0fDA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
              alt="Medical AI Dashboard"
              className="w-full h-64 md:h-80 object-cover"
            />
          </div>
        </div>
      </section>

      {/* Call to Action */}
      <section className="text-center bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-2xl p-8 md:p-12">
        <div className="max-w-3xl mx-auto space-y-6">
          <h2 className="text-3xl md:text-4xl font-bold">
            Ready to Transform Lung Cancer Detection?
          </h2>
          <p className="text-xl text-blue-100">
            Join healthcare professionals who trust LungScan AI for accurate,
            explainable lung cancer screening.
          </p>
          <Button 
            size="lg"
            variant="secondary"
            onClick={() => onNavigate('upload')}
            className="bg-white text-blue-600 hover:bg-slate-100 px-8 py-3"
          >
            <Upload className="w-5 h-5 mr-2" />
            Get Started Today
          </Button>
        </div>
      </section>
    </div>
  );
}