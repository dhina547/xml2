# Quick Start Guide - XML Comparison Tool

## 🚀 Get Running in 5 Minutes

### For Windows Users

#### 1. Backend Setup (PowerShell)

```powershell
# Navigate to backend
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run Flask server
python app.py
```

You'll see: `Running on http://127.0.0.1:5000`

#### 2. Frontend Setup (New Terminal, PowerShell)

```powershell
# Navigate to frontend (from project root)
cd frontend

# Install dependencies
npm install

# Start React dev server
npm start
```

Browser will open at `http://localhost:3000`

---

### For macOS/Linux

#### 1. Backend Setup (Terminal)

```bash
# Navigate to backend
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run Flask server
python app.py
```

#### 2. Frontend Setup (New Terminal)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start React dev server
npm start
```

---

## ✅ Verify Installation

### Test Backend

```bash
curl http://localhost:5000/api/health
```

Should return: `{"status":"healthy",...}`

### Test Frontend

Navigate to `http://localhost:3000` in browser
Should show the upload page

---

## 📝 First Comparison

1. **Create test XML files** (optional):

**File 1 (original.xml):**

```xml
<?xml version="1.0"?>
<root>
  <item id="1">Apple</item>
  <item id="2">Banana</item>
</root>
```

**File 2 (modified.xml):**

```xml
<?xml version="1.0"?>
<root>
  <item id="1">Apple</item>
  <item id="2">Banana</item>
  <item id="3">Cherry</item>
</root>
```

2. **Upload and Compare:**
   - Go to http://localhost:3000
   - Upload both files
   - Click "Compare Files"
   - View results

---

## 🔧 Common Issues & Fixes

### "Cannot find module dependencies"

```bash
cd frontend
npm install
```

### "Port 5000 already in use"

Change port in `backend/.env`:

```env
PORT=5001
```

Then update frontend `.env`:

```env
REACT_APP_API_URL=http://localhost:5001/api
```

### "Backend connection failed"

Ensure Flask is running:

```bash
# Check if process is running
# Windows: Type Ctrl+C to stop, start again
# Check PORT in .env matches

# Restart backend
python app.py
```

### Python not found

```bash
# Make sure Python is installed
python --version

# or try python3
python3 --version
```

---

## 📊 File Size Limits

- **Max file size:** 500 MB (configurable)
- **Max lines:** 100,000+ supported
- **Nesting depth:** Unlimited

---

## 🛑 Stop Services

### Stop Backend (Ctrl+C)

```
In terminal running Flask server, press Ctrl+C
```

### Stop Frontend (Ctrl+C)

```
In terminal running npm start, press Ctrl+C
```

---

## 📚 Next Steps

- Read [README.md](README.md) for full documentation
- Customize settings in `.env` files
- Deploy to cloud (see README.md for options)
- Add authentication (if needed)

---

**Happy Comparing! 🎉**
