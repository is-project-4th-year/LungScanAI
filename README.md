# LungScan AI - Early Lung Cancer Detection System

A comprehensive web-based application for early lung cancer detection using deep learning models. This system provides CT scan analysis, diagnostic reports, and model explainability through Grad-CAM visualizations.

## 🎯 Project Overview

LungScan AI is a full-stack medical imaging analysis platform that uses pre-trained deep learning models (ResNet50 and EfficientNetB0) to detect and classify lung abnormalities in CT scans. The system supports:

- **Automated CT Scan Analysis**: Upload and analyze CT scans in real-time
- **Multiple Model Support**: Compare predictions across different deep learning models
- **Explainable AI**: Grad-CAM visualizations showing model attention regions
- **Comprehensive Reports**: Generate detailed diagnostic reports with confidence scores
- **Patient Management**: Organize scans by patient with full medical record support
- **Model Metrics**: Performance tracking and comparison across models

## 🏗️ Architecture

### Frontend
- **Framework**: React 18 + TypeScript
- **UI Library**: Radix UI + Tailwind CSS
- **Build Tool**: Vite
- **State Management**: React Hooks + localStorage/sessionStorage

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: SQLite (with SQLAlchemy ORM)
- **Authentication**: JWT tokens
- **ML Framework**: TensorFlow/Keras
- **Models**: ResNet50, EfficientNetB0 (fine-tunable)

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Installation

#### 1. Clone the repository
```bash
git clone <repository-url>
cd LungScanAI
```

#### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start backend server
python run.py
```

Backend will be available at: `http://localhost:8000`  
API Documentation: `http://localhost:8000/docs`

#### 3. Frontend Setup
```bash
# From project root
npm install

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

## 📁 Project Structure

```
LungScanAI/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   │   └── v1/
│   │   │       └── endpoints/
│   │   │           ├── auth.py      # Authentication
│   │   │           ├── upload.py    # File uploads
│   │   │           ├── analyze.py   # ML predictions
│   │   │           ├── results.py   # Results retrieval
│   │   │           ├── gradcam.py   # Grad-CAM generation
│   │   │           └── metrics.py   # Model metrics
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Database models (SQLAlchemy)
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # Business logic
│   │       ├── model_service.py     # ML model management
│   │       └── gradcam_service.py   # Grad-CAM generation
│   ├── tests/              # Test suite
│   └── alembic/            # Database migrations
├── src/                    # React frontend
│   ├── components/         # React components
│   │   ├── AuthPage.tsx    # Login/Register
│   │   ├── DashboardPage.tsx
│   │   ├── UploadPage.tsx
│   │   ├── ResultsPage.tsx
│   │   ├── ReportPage.tsx
│   │   └── PatientsPage.tsx
│   ├── services/           # API client
│   │   └── api.ts          # Centralized API service
│   └── styles/             # Global styles
├── model/                  # ML models (ResNet50, EfficientNetB0)
└── README.md              # This file
```

## 🔑 Key Features

### 1. Authentication & Authorization
- User registration and login
- JWT-based authentication
- Role-based access control (Admin/Regular users)
- Session management

### 2. CT Scan Upload & Analysis
- Support for multiple formats (JPEG, PNG, DICOM)
- File validation and size limits
- Automatic patient record creation
- Real-time analysis with confidence scores
- Multiple model selection

### 3. Model Explainability
- Grad-CAM visualizations
- Heatmap overlays showing model attention
- Transparency in AI decision-making

### 4. Diagnostic Reports
- Comprehensive PDF-ready reports
- Confidence scores per class
- Risk level assessment
- Clinical recommendations
- Model performance metrics

### 5. Model Metrics & Comparison
- Performance tracking across models
- Confusion matrices (when ground truth available)
- Per-class metrics (precision, recall, F1)
- Model comparison dashboard
- Statistical analysis

### 6. Patient Management
- Patient record CRUD operations
- Scan history per patient
- Admin-only patient creation
- Automatic patient association

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
pytest -v                    # Verbose output
pytest tests/test_auth.py    # Run specific test file
pytest --cov=app             # With coverage
```

### Frontend Tests
```bash
npm test                     # (if configured)
```

## 📊 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login

### Patients
- `GET /api/v1/patients` - List patients (requires auth)
- `POST /api/v1/patients` - Create patient (admin only)
- `GET /api/v1/patients/{id}` - Get patient details
- `PUT /api/v1/patients/{id}` - Update patient
- `DELETE /api/v1/patients/{id}` - Delete patient

### Upload & Analysis
- `POST /api/v1/upload` - Upload CT scan file
- `POST /api/v1/analyze` - Analyze uploaded scan
- `GET /api/v1/analyze/models` - Get available models

### Results
- `GET /api/v1/results` - Get all scans for current user
- `GET /api/v1/results/{patient_id}` - Get patient's scans
- `GET /api/v1/results/scan/{scan_id}` - Get specific scan result

### Grad-CAM
- `POST /api/v1/gradcam/{scan_id}` - Generate Grad-CAM visualization
- `GET /api/v1/gradcam/{scan_id}` - Get existing Grad-CAM

### Metrics
- `GET /api/v1/metrics/statistics` - Get general statistics
- `GET /api/v1/metrics/model-performance` - Get model performance metrics
- `GET /api/v1/metrics/model-comparison` - Compare models

See `http://localhost:8000/docs` for interactive API documentation.

## 🔧 Configuration

### Backend Environment Variables (.env)
```env
# Database
DATABASE_URL=sqlite:///./lungscan.db

# JWT
JWT_SECRET_KEY=your-secret-key-here
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=120

# Models
MODEL_PATH=../model
DEFAULT_MODEL=ResNet50_advanced_best_tf215
USE_IMAGENET_NORMALIZATION=True

# File Upload
MAX_UPLOAD_SIZE=52428800  # 50MB
ALLOWED_EXTENSIONS=.jpg,.jpeg,.png,.dcm,.dicom

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### Frontend Environment Variables (.env)
```env
VITE_API_URL=http://localhost:8000/api/v1
```

## 📈 Model Fine-Tuning

See `backend/FINE_TUNING_GUIDE.md` for detailed instructions on fine-tuning models.

### Quick Start
```bash
cd backend
python fine_tune_model.py \
  --model ResNet50_advanced_best_tf215 \
  --data training_data \
  --epochs 20 \
  --freeze-base
```

For Kaggle fine-tuning, see `backend/FINE_TUNING_GUIDE.md`.

## 🐛 Troubleshooting

### Model Loading Issues
If models fail to load, see `backend/MODEL_LOADING_FIX.md` for solutions.

### Common Issues
1. **Models not loading**: Re-save models using `backend/resave_models.py`
2. **Import errors**: Ensure virtual environment is activated
3. **Database errors**: Run `alembic upgrade head`
4. **CORS errors**: Check `CORS_ORIGINS` in backend `.env`

## 📚 Documentation

- **Backend README**: `backend/README.md`
- **Model Loading Fix**: `backend/MODEL_LOADING_FIX.md`
- **Fine-Tuning Guide**: `backend/FINE_TUNING_GUIDE.md`
- **API Documentation**: `http://localhost:8000/docs` (when server is running)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

[Your License Here]

## 👥 Authors

[Your Name/Team]

## 🙏 Acknowledgments

- Pre-trained models adapted from medical imaging research
- Grad-CAM implementation based on original paper
- UI components from Radix UI

## 📞 Support

For issues and questions:
- Check documentation in `backend/` directory
- Review API docs at `/docs` endpoint
- Create an issue on the repository

---

**Note**: This is a research/educational project. For clinical use, proper validation, certification, and regulatory approval are required.
