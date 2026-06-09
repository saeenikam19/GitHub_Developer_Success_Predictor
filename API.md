# API Documentation

## Overview

The GitHub Developer Success Predictor API is a RESTful service built with FastAPI. All endpoints return JSON responses and are documented with OpenAPI/Swagger.

### Base URL

- Development: `http://localhost:8000`
- Production: `https://your-domain.com`

### Documentation

- **Interactive Docs**: `/docs` (Swagger UI)
- **Alternative Docs**: `/redoc` (ReDoc)

---

## Endpoints

### Health & Status

#### GET /health

Health check endpoint. Returns API status and model availability.

**Response** (200 OK):
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Response** (when model not trained):
```json
{
  "status": "model_not_loaded",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

#### GET /

Root endpoint returning API information.

**Response** (200 OK):
```json
{
  "message": "GitHub Developer Success Predictor API",
  "docs": "/docs",
  "redoc": "/redoc"
}
```

---

### Analysis Endpoints

#### POST /analyze

Analyze a GitHub profile and generate prediction with explanations.

**Request**:
```json
{
  "username": "github_username"
}
```

**Response** (200 OK):
```json
{
  "username": "octocat",
  "score": 82,
  "prediction": "Likely Shortlisted",
  "confidence": 0.94,
  "strengths": [
    {
      "feature": "Star Attraction",
      "impact": 0.15,
      "value": 0.78
    },
    {
      "feature": "Repository Productivity",
      "impact": 0.12,
      "value": 0.65
    }
  ],
  "weaknesses": [
    {
      "feature": "Language Diversity",
      "impact": -0.08,
      "value": 0.35
    }
  ],
  "recommendations": [
    "Expand your technical skills. Learn and work with additional programming languages."
  ],
  "metrics": {
    "followers": 1234,
    "following": 567,
    "public_repos": 89,
    "total_stars": 2341,
    "total_forks": 456,
    "languages": {
      "Python": 12,
      "JavaScript": 8,
      "TypeScript": 5
    },
    "account_age_days": 2345,
    "pull_requests_created": 123,
    "issues_opened": 45
  }
}
```

**Error Responses**:
- 404: User not found
- 400: Invalid request (model not trained)
- 500: Server error

---

#### POST /analyze/extended

Extended analysis with job role and technology recommendations.

**Request**: Same as `/analyze`

**Response** (200 OK):
Includes all fields from `/analyze` plus:
```json
{
  "technology_recommendations": [
    {
      "technology": "Python (Data Science, Backend)",
      "current_level": 0.8,
      "message": "Strengthen Python skills. Python expertise is highly valued.",
      "action": "Create projects using Python and contribute to related open-source projects."
    }
  ],
  "role_recommendations": [
    {
      "role": "Backend Developer",
      "match_score": 87.5,
      "key_technologies": ["Python", "Java", "Go", "Node", "CSharp"]
    },
    {
      "role": "Full Stack Developer",
      "match_score": 76.2,
      "key_technologies": ["Python", "JavaScript", "React", "Node", "Docker"]
    }
  ]
}
```

---

### Recommendations Endpoint

#### GET /recommendations/{username}

Get detailed improvement recommendations for a developer.

**Parameters**:
- `username` (string, required): GitHub username

**Response** (200 OK):
```json
{
  "username": "octocat",
  "score": 82,
  "recommendations": [
    {
      "feature": "language_diversity",
      "message": "Expand your technical skills. Learn and work with additional programming languages.",
      "priority": "low",
      "current_value": 0.35,
      "target_value": 0.6,
      "gap": 0.25
    }
  ],
  "actionable_steps": [
    "1. Expand your technical skills. Learn and work with additional programming languages."
  ],
  "potential_score_improvement": 87.5,
  "growth_path": {
    "level": "Proficient",
    "next_milestone": "Expert",
    "actions": [
      "Contribute to major open-source projects",
      "Build projects with 50+ stars",
      "Share knowledge through documentation",
      "Collaborate with experienced developers"
    ]
  }
}
```

---

### Feature Importance Endpoint

#### GET /feature-importance

Get feature importance rankings from the trained model.

**Response** (200 OK):
```json
{
  "total_features": 50,
  "features": [
    {
      "feature": "star_attraction",
      "importance": 0.128
    },
    {
      "feature": "repository_quality",
      "importance": 0.095
    },
    {
      "feature": "pull_request_activity",
      "importance": 0.087
    }
  ]
}
```

---

### Model Management Endpoints

#### POST /train

Train or retrain the model with synthetic data.

**Note**: This operation runs in background and may take several minutes.

**Response** (200 OK):
```json
{
  "status": "training",
  "message": "Model training started. This may take a few minutes."
}
```

**Behavior**:
- Generates synthetic dataset (500 samples)
- Trains XGBoost model
- Saves model to disk
- Updates in-memory cache

---

## Error Handling

### Error Response Format

All errors return JSON with status code:

```json
{
  "error": "Error message",
  "status_code": 400
}
```

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (validation failed, model not trained) |
| 404 | User Not Found |
| 500 | Server Error |

---

## Request/Response Models

### AnalysisRequest

```python
{
  "username": str  # Required, GitHub username
}
```

### AnalysisResponse

```python
{
  "username": str,
  "score": int,  # 0-100
  "prediction": str,  # "Likely Shortlisted" or "May Not Be Shortlisted"
  "confidence": float,  # 0-1
  "strengths": List[FeatureContribution],
  "weaknesses": List[FeatureContribution],
  "recommendations": List[str],
  "metrics": MetricsResponse
}
```

### FeatureContribution

```python
{
  "feature": str,
  "impact": float,  # Contribution to prediction
  "value": float  # Feature value
}
```

### MetricsResponse

```python
{
  "followers": int,
  "following": int,
  "public_repos": int,
  "total_stars": int,
  "total_forks": int,
  "languages": Dict[str, int],
  "account_age_days": int,
  "pull_requests_created": int,
  "issues_opened": int
}
```

---

## Authentication

Currently, the API does not require authentication. In production, consider:

1. **API Key Authentication**: For tracking usage
2. **OAuth 2.0**: For federated identity
3. **JWT Tokens**: For session management

---

## Rate Limiting

Production deployments should implement rate limiting:

- **Per IP**: 100 requests/minute
- **Per User**: 1000 requests/hour
- **Per Model Training**: 1 per hour

---

## CORS Configuration

Current CORS settings allow requests from:
- All origins (`*`)
- All methods (GET, POST, PUT, DELETE)
- All headers

Restrict in production:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

---

## Caching

The API implements in-memory caching:
- **Cache Size**: 1000 analysis results
- **Cache Key**: GitHub username (lowercase)
- **TTL**: Indefinite (until eviction)

Cached results are returned immediately for repeated queries.

---

## Example Usage

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

# Analyze profile
response = requests.post(
    f"{BASE_URL}/analyze",
    json={"username": "octocat"}
)

data = response.json()
print(f"Score: {data['score']}%")
print(f"Prediction: {data['prediction']}")
print(f"Confidence: {data['confidence']:.1%}")
```

### JavaScript/Fetch

```javascript
const BASE_URL = 'http://localhost:8000';

async function analyzeProfile(username) {
  const response = await fetch(`${BASE_URL}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username })
  });

  const data = await response.json();
  console.log(`Score: ${data.score}%`);
  console.log(`Prediction: ${data.prediction}`);
}

analyzeProfile('octocat');
```

### cURL

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"username":"octocat"}'
```

---

## Troubleshooting

### "Model not trained yet"

**Problem**: 404 error on `/analyze`

**Solution**:
1. POST to `/train` to train the model
2. Wait for training to complete
3. Check `/health` status

### High latency on first request

**Expected**: First GitHub API call takes 2-5 seconds. Subsequent cached requests are instant.

### Rate limit exceeded

**Problem**: "API rate limit exceeded" error

**Solution**:
1. Provide GitHub token via `GITHUB_TOKEN` env variable
2. Implement exponential backoff in client
3. Cache results client-side

---

## API Versioning

Current version: **1.0.0**

Future versions will maintain backward compatibility with versioning scheme:
- `/v1/analyze`
- `/v2/analyze`

---

## Support

For API issues:
1. Check `/docs` for interactive documentation
2. Review error messages and HTTP status codes
3. Check logs for backend errors
4. Open GitHub issue with request/response examples
