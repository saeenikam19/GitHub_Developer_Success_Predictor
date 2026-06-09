@echo off
REM Quick Start Script for GitHub Developer Success Predictor (Windows)

setlocal enabledelayedexpansion

echo.
echo ========================================================
echo GitHub Developer Success Predictor - Quick Start
echo ========================================================
echo.

REM Check prerequisites
echo Checking prerequisites...

python --version >nul 2>&1
if errorlevel 1 (
    echo Python 3.11+ not found. Please install it first.
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo Node.js 18+ not found. Please install it first.
    exit /b 1
)

echo [OK] Python and Node.js found
echo.

REM Setup Backend
echo Setting up backend...
cd backend

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt >nul 2>&1

if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
    echo WARNING: Please edit backend\.env with your GitHub token
)

if not exist "..\models" mkdir ..\models

echo [OK] Backend setup complete
echo.

REM Setup Frontend
echo Setting up frontend...
cd ..\frontend

echo Installing Node dependencies...
npm install >nul 2>&1

echo [OK] Frontend setup complete
echo.

REM Train model
echo Training ML model...
cd ..\backend

python << 'EOF'
print("Generating synthetic training data...")
from model_training import generate_sample_dataset, ModelTrainer

df = generate_sample_dataset(n_samples=500)

print("Training XGBoost model...")
trainer = ModelTrainer()
results = trainer.train(df, tune_hyperparams=False)

print("Saving model...")
trainer.save_model()

print(f"[OK] Model trained successfully!")
print(f"  - Accuracy: {results['test_accuracy']:.1%}")
print(f"  - ROC-AUC: {results['test_roc_auc']:.3f}")
print(f"  - F1-Score: {results['test_f1']:.3f}")
EOF

echo.
echo ========================================================
echo Setup Complete! 
echo ========================================================
echo.
echo To start the application:
echo.
echo Terminal 1 - Backend:
echo   cd backend
echo   venv\Scripts\activate.bat
echo   uvicorn app:app --reload
echo.
echo Terminal 2 - Frontend:
echo   cd frontend
echo   npm run dev
echo.
echo Then open http://localhost:3000 in your browser!
echo.
echo API Documentation: http://localhost:8000/docs
echo.

pause
