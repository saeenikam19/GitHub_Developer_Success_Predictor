#!/bin/bash
# Quick Start Script for GitHub Developer Success Predictor

set -e  # Exit on error

echo "═══════════════════════════════════════════════════════"
echo "GitHub Developer Success Predictor - Quick Start"
echo "═══════════════════════════════════════════════════════"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "${YELLOW}Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo "${RED}Python 3.11+ not found. Please install it first.${NC}"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "${RED}Node.js 18+ not found. Please install it first.${NC}"
    exit 1
fi

echo "${GREEN}✓ Python and Node.js found${NC}"
echo ""

# Setup Backend
echo "${YELLOW}Setting up backend...${NC}"
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "${YELLOW}  ⚠ Please edit backend/.env with your GitHub token${NC}"
fi

# Create models directory
mkdir -p ../models

echo "${GREEN}✓ Backend setup complete${NC}"
echo ""

# Setup Frontend
echo "${YELLOW}Setting up frontend...${NC}"
cd ../frontend

# Install dependencies
echo "Installing Node dependencies..."
npm install > /dev/null 2>&1

echo "${GREEN}✓ Frontend setup complete${NC}"
echo ""

# Train model
echo "${YELLOW}Training ML model...${NC}"
cd ../backend

python3 << 'EOF'
print("Generating synthetic training data...")
from model_training import generate_sample_dataset, ModelTrainer

df = generate_sample_dataset(n_samples=500)

print("Training XGBoost model...")
trainer = ModelTrainer()
results = trainer.train(df, tune_hyperparams=False)

print("Saving model...")
trainer.save_model()

print(f"✓ Model trained successfully!")
print(f"  - Accuracy: {results['test_accuracy']:.1%}")
print(f"  - ROC-AUC: {results['test_roc_auc']:.3f}")
print(f"  - F1-Score: {results['test_f1']:.3f}")
EOF

echo ""
echo "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo "${GREEN}Setup Complete! 🎉${NC}"
echo "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo ""
echo "To start the application:"
echo ""
echo "${YELLOW}Terminal 1 - Backend:${NC}"
echo "  cd backend"
echo "  source venv/bin/activate  # Windows: venv\\Scripts\\activate"
echo "  uvicorn app:app --reload"
echo ""
echo "${YELLOW}Terminal 2 - Frontend:${NC}"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Then open http://localhost:3000 in your browser!"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo ""
