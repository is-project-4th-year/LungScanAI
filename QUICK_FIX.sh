#!/bin/bash
# Quick fix script - Downgrade to TensorFlow 2.13 so models load

echo "🔧 Quick Fix: Downgrading TensorFlow to 2.13.0"
echo "This will allow your models to load immediately."
echo ""

cd backend
source venv/bin/activate

echo "📦 Installing TensorFlow 2.13.0..."
pip install tensorflow==2.13.0

echo ""
echo "✅ Done! Now restart your server:"
echo "   python run.py"
echo ""
echo "Your models should load successfully now!"

