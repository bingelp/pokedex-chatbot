#!/bin/bash
# Quick setup script for the entire project

echo "🚀 Pokedex Chatbot - Quick Setup"
echo "================================"

# Backend setup
echo ""
echo "📦 Setting up backend..."
cd backend

python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Created .env file - please add your OPENAI_API_KEY"
fi

cd ..

# Frontend setup
echo ""
echo "🎨 Setting up frontend..."
cd frontend
npm install
cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  ./run_all.sh"
echo ""
echo "Or run separately:"
echo "  Backend:  cd backend && ./run.sh"
echo "  Frontend: cd frontend && npm run dev"
