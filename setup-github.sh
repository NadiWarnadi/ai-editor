#!/bin/bash
# setup-github.sh

echo "🚀 Setting up GitHub repository for AI Editor Portfolio"

# 1. Initialize git
git init
git branch -M main

# 2. Create all necessary files
echo "📁 Creating project structure..."

# Create directories
mkdir -p .github/workflows
mkdir -p backend/app/{routes,models,utils,services}
mkdir -p frontend/{public,src}
mkdir -p deployment/{nginx,scripts}
mkdir -p docs tests

# 3. Create basic files
cat > LICENSE << 'EOF'
MIT License
...
EOF

cat > .gitignore << 'EOF'
...
EOF

# 4. Create minimal backend
cat > backend/app/main.py << 'EOF'
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Editor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "AI Editor API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
EOF

# 5. Create requirements.txt
cat > backend/requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
pillow==10.1.0
opencv-python-headless==4.8.1.78
numpy==1.24.3
aiofiles==23.2.1
python-dotenv==1.0.0
pydantic==2.5.0
redis==5.0.1
celery==5.3.4
EOF

# 6. Add, commit and push
git add .
git commit -m "Initial commit: AI Video & Image Editor Portfolio Project"

echo "✅ Setup complete!"
echo "👉 Next steps:"
echo "1. Create repository on GitHub"
echo "2. Run: git remote add origin https://github.com/YOUR_USERNAME/ai-editor.git"
echo "3. Run: git push -u origin main"