# GitHub Developer Success Predictor

A production-ready full-stack web application that predicts the probability of a software developer being shortlisted for a job based on their GitHub profile. Built with machine learning (XGBoost), explainable AI (SHAP), and modern web technologies.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![React](https://img.shields.io/badge/React-18.2+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0+-orange)
![License](https://img.shields.io/badge/License-MIT-green)

## 🎯 Project Overview

This application analyzes GitHub developer profiles and predicts shortlisting probability using machine learning. It provides:

- **Prediction Score**: 0-100% probability of being shortlisted
- **Profile Analysis**: Detailed breakdown of strengths and weaknesses
- **SHAP Explanations**: Understand exactly what drives the prediction
- **Personalized Recommendations**: Actionable steps to improve profile
- **Job Role Matching**: Suitability for different development roles
- **Technology Insights**: Recommended technologies to learn

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- GitHub Personal Access Token (optional, for higher API limits)

### Local Development

#### 1. Clone and Setup

```bash
# Navigate to project directory
cd GitHub_Developer_Success_Predictor

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup frontend
cd ../frontend
npm install
```

#### 2. Configure Environment

Backend (`.env`):
```bash
GITHUB_TOKEN=your_github_token_here
DATABASE_URL=sqlite:///./developer_predictor.db
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_URL=http://localhost:3000
```

#### 3. Train the Model

```bash
cd backend
python -c "from model_training import generate_sample_dataset, ModelTrainer; df = generate_sample_dataset(500); trainer = ModelTrainer(); trainer.train(df); trainer.save_model()"
```

#### 4. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn app:app --reload
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
# Frontend available at http://localhost:3000
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Access:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

## 📋 Features

### GitHub Profile Analysis

Analyzes multiple dimensions of your GitHub profile:

**Profile Metrics**
- Followers/Following ratio
- Account age
- Public repositories count
- Profile completeness

**Repository Metrics**
- Total stars and forks
- Average repository quality
- Repository with documentation
- Repository size

**Contribution Metrics**
- Total commits estimate
- Pull requests created/merged
- Issues opened/closed
- Contribution streak

**Activity Metrics**
- Last active date
- Recent activity count
- Contribution consistency

**Technology Metrics**
- Programming languages used
- Framework expertise (React, Django, etc.)
- DevOps tools (Docker, Kubernetes)
- ML frameworks (TensorFlow, PyTorch)

### Machine Learning Model

**Algorithm**: XGBoost Classifier
- **Training Data**: Synthetic dataset (500+ samples)
- **Features**: 50+ engineered features
- **Target**: Binary classification (Shortlisted/Not Shortlisted)
- **Performance**: ~94% accuracy, 0.95 ROC-AUC

**Model Pipeline**:
```
Raw GitHub Data
    ↓
Feature Engineering
    ↓
Data Normalization
    ↓
XGBoost Classification
    ↓
SHAP Explanation
    ↓
Recommendations
```

### Explainability (SHAP)

Understand prediction drivers:
- Top positive contributing features
- Top negative contributing features
- Feature impact visualization
- Contribution strength analysis

### Recommendation Engine

Personalized suggestions:
- Priority-based recommendations
- Actionable improvement steps
- Technology recommendations
- Growth path guidance

### Job Role Matching

Suitable roles based on profile:
- Backend Developer
- Frontend Developer
- Full Stack Developer
- Data Scientist
- DevOps Engineer
- ML Engineer

## 🏗️ Architecture

### Tech Stack

**Backend**
- FastAPI (async web framework)
- XGBoost (ML model)
- SHAP (explainability)
- Scikit-learn (preprocessing)
- Pandas/NumPy (data processing)
- SQLAlchemy (ORM)
- PostgreSQL/SQLite (database)

**Frontend**
- React 18 (UI framework)
- Vite (build tool)
- Tailwind CSS (styling)
- Recharts (data visualization)
- Axios (HTTP client)

**Deployment**
- Docker (containerization)
- Docker Compose (orchestration)
- Render/Railway/Vercel (optional hosting)

### Project Structure

```
github-developer-success-predictor/
├── backend/
│   ├── app.py                    # FastAPI application
│   ├── github_service.py         # GitHub API integration
│   ├── feature_engineering.py    # Feature extraction
│   ├── model_training.py         # Model training pipeline
│   ├── predictor.py              # Prediction & SHAP
│   ├── recommendation_engine.py  # Recommendations
│   ├── database.py               # Database models
│   ├── schemas.py                # Pydantic schemas
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── HomePage.jsx
│   │   │   ├── AnalysisPage.jsx
│   │   │   └── AnalyticsPage.jsx
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── Footer.jsx
│   │   │   ├── ScoreCard.jsx
│   │   │   ├── StrengthsWeaknesses.jsx
│   │   │   └── RecommendationsCard.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   └── .gitignore
├── models/                       # Trained models
│   ├── xgboost_model.pkl
│   └── feature_names.pkl
├── data/                         # Training data
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
├── API.md                        # API documentation
└── README.md
```

## 📚 API Endpoints

All endpoints are documented with Swagger UI at `/docs`

### Analysis Endpoints

**POST /analyze**
Analyze a GitHub profile and get prediction
```json
{
  "username": "github_username"
}
```

Response:
```json
{
  "username": "github_username",
  "score": 75,
  "prediction": "Likely Shortlisted",
  "confidence": 0.92,
  "strengths": [...],
  "weaknesses": [...],
  "recommendations": [...],
  "metrics": {...}
}
```

**POST /analyze/extended**
Extended analysis with job roles and tech recommendations

**GET /recommendations/{username}**
Get detailed recommendations for improvement

**GET /feature-importance**
Get model feature importance rankings

**POST /train**
Train/retrain the model (background task)

**GET /health**
Health check endpoint

## 🔧 Configuration

### Environment Variables

```bash
# GitHub API
GITHUB_TOKEN=your_token           # Optional, increases rate limit

# Database
DATABASE_URL=sqlite:///./predictor.db  # SQLite for dev
# Or: postgresql://user:pass@localhost/predictor

# API
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true

# Frontend
FRONTEND_URL=http://localhost:3000
```

## 📊 Model Training

### Training Data

The model uses synthetic data for demonstration. To train with real data:

```python
from model_training import ModelTrainer, create_training_dataframe
import pandas as pd

# Prepare your data
df = create_training_dataframe(metrics_list, labels)

# Train model
trainer = ModelTrainer()
results = trainer.train(df, tune_hyperparams=True)

# Save model
trainer.save_model()
```

### Hyperparameter Tuning

```python
trainer = ModelTrainer()
results = trainer.train(df, tune_hyperparams=True)
# Performs GridSearchCV with 5-fold CV
```

## 🎨 Frontend Features

- **Dark Mode**: Modern dark theme with glassmorphism effects
- **Responsive Design**: Mobile, tablet, and desktop optimized
- **Real-time Charts**: Recharts for data visualization
- **Loading States**: Smooth loading indicators
- **Error Handling**: Comprehensive error messages
- **Animations**: Fade-in and slide-in animations

## 🔐 Security

- Input validation on all endpoints
- CORS configuration for cross-origin requests
- Rate limiting (via API gateway in production)
- Environment variable protection
- SQL injection prevention via SQLAlchemy

## 📈 Performance

- FastAPI async endpoints for better throughput
- In-memory caching for analysis results
- Optimized XGBoost model for fast predictions
- Frontend code splitting with Vite
- Database connection pooling

## 🚀 Deployment

### Render

1. Create Render account
2. Connect GitHub repository
3. Create Backend Service (Web)
4. Create Frontend Service (Static Site)
5. Set environment variables

### Railway

1. Connect GitHub
2. Add service for backend
3. Add service for frontend
4. Configure environment

### Docker Hub

```bash
# Build images
docker build -f Dockerfile.backend -t your-username/dev-predictor-backend .
docker build -f Dockerfile.frontend -t your-username/dev-predictor-frontend .

# Push to Docker Hub
docker push your-username/dev-predictor-backend
docker push your-username/dev-predictor-frontend
```

## 📚 Additional Documentation

- [API Documentation](API.md) - Detailed endpoint documentation
- [Model Documentation](MODEL.md) - ML model details and metrics
- [Development Guide](DEVELOPMENT.md) - Contributing guide

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Submit a Pull Request

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- XGBoost for the excellent machine learning library
- SHAP for explainability toolkit
- FastAPI for the modern Python framework
- React for the frontend framework
- GitHub API for data access

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review API documentation at `/docs`

## 🎓 Learning Resources

- [GitHub API Documentation](https://docs.github.com/en/rest)
- [XGBoost Documentation](https://xgboost.readthedocs.io/)
- [SHAP Documentation](https://shap.readthedocs.io/)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)
- [React Documentation](https://react.dev/)

---

**Happy Predicting! 🚀**
