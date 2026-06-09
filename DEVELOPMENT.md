# Development Guide

## Project Setup

### Prerequisites

- **Python**: 3.11 or higher
- **Node.js**: 18 or higher
- **Git**: Latest version
- **Virtual Environment**: venv or conda

### Initial Setup

```bash
# Clone repository
git clone https://github.com/your-username/GitHub_Developer_Success_Predictor.git
cd GitHub_Developer_Success_Predictor

# Create directory structure
mkdir -p models data backend/models frontend/src/{pages,components,services}
```

---

## Backend Development

### Virtual Environment

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Update pip (recommended)
pip install --upgrade pip
```

### Running Locally

```bash
# Terminal 1: Start FastAPI server
cd backend
source venv/bin/activate  # Activate venv
uvicorn app:app --reload --host 0.0.0.0 --port 8000

# API Docs: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

### Testing Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Train model
curl -X POST http://localhost:8000/train

# Analyze profile
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"username":"octocat"}'

# Get recommendations
curl http://localhost:8000/recommendations/octocat

# Feature importance
curl http://localhost:8000/feature-importance
```

### Code Structure

```
backend/
├── app.py                    # FastAPI application (500 lines)
├── github_service.py         # GitHub API integration (350 lines)
├── feature_engineering.py    # Feature extraction (300 lines)
├── model_training.py         # ML training pipeline (400 lines)
├── predictor.py              # Prediction & SHAP (250 lines)
├── recommendation_engine.py  # Recommendations (350 lines)
├── database.py               # Database models (300 lines)
└── schemas.py                # Pydantic schemas (250 lines)
```

### Adding New Features

1. **New Endpoint**:
   - Add route in `app.py`
   - Create schema in `schemas.py`
   - Implement business logic in service files

2. **New Feature**:
   - Add calculation in `feature_engineering.py`
   - Update `FeatureEngineer.engineer_features()`
   - Retrain model

3. **Database Changes**:
   - Update models in `database.py`
   - Run migrations (or recreate DB)

### Debugging

```python
# Add logging
import logging
logger = logging.getLogger(__name__)
logger.info(f"Processing {username}")

# Use debugger
import pdb; pdb.set_trace()

# Print statements
print(f"Debug value: {variable}")
```

### Code Standards

- **Style Guide**: PEP 8
- **Line Length**: 88 characters (Black formatter)
- **Type Hints**: Use type annotations
- **Docstrings**: Google style

```python
def analyze_profile(username: str) -> Dict:
    """
    Analyze GitHub profile.
    
    Args:
        username: GitHub username
        
    Returns:
        Dictionary with analysis results
        
    Raises:
        GitHubServiceError: If API call fails
    """
    pass
```

### Performance Tips

- Use caching for repeated queries
- Implement async/await for I/O operations
- Profile code with `cProfile`
- Monitor memory usage with `memory_profiler`

---

## Frontend Development

### Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
# Frontend: http://localhost:3000
```

### Project Structure

```
frontend/src/
├── pages/
│   ├── HomePage.jsx         # Landing page
│   ├── AnalysisPage.jsx     # Results display
│   └── AnalyticsPage.jsx    # Charts & analytics
├── components/
│   ├── Header.jsx
│   ├── Footer.jsx
│   ├── ScoreCard.jsx
│   ├── StrengthsWeaknesses.jsx
│   └── RecommendationsCard.jsx
├── services/
│   └── api.js               # API client
├── App.jsx                  # Main component
├── main.jsx                 # Entry point
└── index.css                # Global styles
```

### Adding Components

```jsx
// src/components/MyComponent.jsx
export default function MyComponent({ prop1, prop2 }) {
  return (
    <div className="glass-effect-dark p-6">
      <h2 className="text-2xl font-bold">{prop1}</h2>
      <p>{prop2}</p>
    </div>
  )
}
```

### Styling with Tailwind

```jsx
// Use utility classes
<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
  <div className="glass-effect-dark p-6 rounded-xl">
    Content
  </div>
</div>
```

### State Management

```jsx
// Using useState
const [analysisData, setAnalysisData] = useState(null)
const [loading, setLoading] = useState(false)

// Update state
setAnalysisData(newData)
```

### Making API Calls

```jsx
// Using axios via api service
import apiService from './services/api'

const handleAnalyze = async (username) => {
  try {
    const data = await apiService.analyzeProfile(username)
    setAnalysisData(data)
  } catch (error) {
    setError(error.message)
  }
}
```

### Building

```bash
# Build for production
npm run build

# Output: frontend/dist/
# Static files ready to serve
```

### Code Standards

- **Style**: ES6+, functional components
- **Naming**: camelCase for files, PascalCase for components
- **Format**: Prettier/ESLint (auto-format on save)

---

## Testing

### Backend Tests

```python
# Test a feature
def test_feature_engineering():
    from feature_engineering import FeatureEngineer
    
    engineer = FeatureEngineer()
    metrics = {
        'followers': 100,
        'following': 50,
        'public_repos': 20,
        # ... more metrics
    }
    
    features, names = engineer.engineer_features(metrics)
    assert len(features) == len(names)
    assert all(0 <= v <= 1 for v in features.values())

# Run tests
pytest tests/ -v
```

### Frontend Tests

```bash
# Using Vitest
npm test

# Coverage
npm run test:coverage
```

---

## Database Management

### Initialization

```python
# Initialize database
from database import init_db
init_db()

# Tables created automatically
```

### Migrations (with Alembic)

```bash
# Create migration
alembic revision --autogenerate -m "Add new column"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Queries

```python
from database import SessionLocal, AnalysisRecordDB

db = SessionLocal()

# Create
record = AnalysisRecordDB(username='user', score=75, ...)
db.add(record)
db.commit()

# Read
user = db.query(AnalysisRecordDB).filter_by(username='user').first()

# Update
user.score = 80
db.commit()

# Delete
db.delete(user)
db.commit()
```

---

## Docker Development

### Build Images

```bash
# Backend
docker build -f Dockerfile.backend -t dev-predictor-backend .

# Frontend
docker build -f Dockerfile.frontend -t dev-predictor-frontend .
```

### Run with Docker Compose

```bash
# Build and start
docker-compose up --build

# Logs
docker-compose logs -f

# Stop
docker-compose down

# Remove volumes
docker-compose down -v
```

### Debugging in Docker

```bash
# Shell into container
docker-compose exec backend /bin/bash
docker-compose exec frontend /bin/sh

# View logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild single service
docker-compose build backend
docker-compose up backend
```

---

## Git Workflow

### Branching Strategy

```bash
# Main branch
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/add-new-endpoint

# Make changes
git add .
git commit -m "feat: add new endpoint for X"

# Push
git push origin feature/add-new-endpoint

# Create Pull Request on GitHub
# Request reviews
# Merge after approval

# Update local main
git checkout main
git pull origin main
```

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructure
- `test`: Test additions
- `chore`: Maintenance

Example:
```
feat: add GitHub GraphQL support

Implement GraphQL queries for better performance
and more detailed contributor information.

Closes #123
```

---

## Performance Optimization

### Backend

1. **Caching**:
   ```python
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def expensive_operation(param):
       return result
   ```

2. **Async Operations**:
   ```python
   async def fetch_data():
       # Async GitHub API calls
       pass
   ```

3. **Database Indexing**:
   ```python
   username = Column(String, index=True)
   ```

### Frontend

1. **Code Splitting**:
   ```jsx
   const LazyComponent = lazy(() => import('./component'))
   ```

2. **Memoization**:
   ```jsx
   const MemoComponent = memo(MyComponent)
   ```

3. **Bundle Analysis**:
   ```bash
   npm run build -- --analyze
   ```

---

## Deployment Preparation

### Environment Files

```bash
# Backend
cp backend/.env.example backend/.env
# Edit backend/.env with real values

# Frontend
cp frontend/.env.example frontend/.env
# Edit frontend/.env with API URL
```

### Pre-deployment Checklist

- [ ] Tests passing
- [ ] No console errors/warnings
- [ ] Code formatted (Black, Prettier)
- [ ] Linting passes (pylint, ESLint)
- [ ] Documentation updated
- [ ] Environment variables configured
- [ ] Database migrations applied
- [ ] Model trained and saved

### Build Artifacts

```bash
# Backend
# No build needed (pure Python)

# Frontend
npm run build
# Creates: frontend/dist/
```

---

## Troubleshooting

### Backend Issues

**Import Error**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Model Not Found**:
```python
# Train model
from model_training import ModelTrainer
trainer = ModelTrainer()
trainer.train(df)
trainer.save_model()
```

**Database Lock**:
```bash
# Remove lock file
rm developer_predictor.db-wal
rm developer_predictor.db-shm
```

### Frontend Issues

**npm install fails**:
```bash
rm package-lock.json node_modules
npm install
```

**Vite dev server not starting**:
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
npm run dev
```

---

## Contributing

### Code Review Checklist

- [ ] Code follows style guide
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No console errors
- [ ] Performance acceptable
- [ ] No breaking changes

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change

## Testing
How to test the changes

## Screenshots
If applicable

## Checklist
- [ ] Tests passing
- [ ] Documentation updated
- [ ] No breaking changes
```

---

## Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [XGBoost](https://xgboost.readthedocs.io/)
- [SHAP](https://shap.readthedocs.io/)

---

## Support

- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Documentation**: README.md, API.md, MODEL.md

---

Happy coding! 🚀
