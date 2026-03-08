# XML Comparison Tool

A **production-ready web application** for comparing large XML files side-by-side. Built with **React** (frontend) and **Flask** (backend), supporting deep structural comparison with efficient streaming parsing.

## Features

✨ **Core Capabilities**

- 📦 Upload and compare two XML files
- 🔍 Deep structural comparison (tags, attributes, text content)
- 🚀 Handle very large XML files (100,000+ lines) efficiently
- 📊 Side-by-side visual diff using React Diff Viewer
- 📈 Automatic change detection (ADDED, REMOVED, MODIFIED)
- 📥 Download comparison reports (JSON/TXT formats)
- ⚡ Streaming XML parsing for memory efficiency
- 🎨 Beautiful, responsive UI

## System Architecture

```
User Upload
    ↓
React Upload Page (File Selection)
    ↓
Flask API (/api/compare)
    ↓
Temporary File Storage
    ↓
XML Parser (lxml streaming)
    ↓
Tree Builder (XML → Tree Structure)
    ↓
Hash Generator (Subtree Hashing)
    ↓
Diff Engine (Tree Comparison)
    ↓
Difference Formatter (JSON Output)
    ↓
API Response
    ↓
React Result Page (React Diff Viewer)
```

## Project Structure

```
xml-comparison-tool/
├── backend/
│   ├── app.py                    # Flask application
│   ├── config.py                 # Configuration settings
│   ├── xml_compare_engine.py      # Core comparison logic
│   ├── requirements.txt           # Python dependencies
│   ├── .env                       # Environment variables
│   ├── .gitignore                 # Git ignore rules
│   ├── utils/
│   │   └── file_utils.py          # File handling utilities
│   └── uploads/                   # Temporary uploads directory
│
├── frontend/
│   ├── package.json               # NPM configuration
│   ├── .env                       # Frontend environment variables
│   ├── .gitignore                 # Git ignore rules
│   ├── public/
│   │   └── index.html             # HTML entry point
│   └── src/
│       ├── index.js               # React entry point
│       ├── App.jsx                # Main app component
│       ├── App.css                # Global styles
│       ├── api/
│       │   └── api.js             # API client
│       └── components/
│           ├── UploadPage.jsx      # Upload interface
│           ├── UploadPage.css
│           ├── ResultPage.jsx      # Results display
│           ├── ResultPage.css
│           ├── SummaryPanel.jsx    # Statistics panel
│           └── SummaryPanel.css
│
└── README.md                      # This file
```

## Quick Start

### Prerequisites

- **Python 3.8+**
- **Node.js 14+** and npm
- **pip** (Python package manager)

### Backend Setup

1. **Navigate to backend directory:**

   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment (optional):**
   - Edit `.env` to adjust settings (port, CORS origins, etc.)

5. **Run Flask server:**

   ```bash
   python app.py
   ```

   Server will start at `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory:**

   ```bash
   cd frontend
   ```

2. **Install dependencies:**

   ```bash
   npm install
   ```

3. **Start development server:**

   ```bash
   npm start
   ```

   App will open at `http://localhost:3000`

## API Documentation

### Endpoints

#### Health Check

```
GET /api/health
```

Check if backend is running.

**Response:**

```json
{
  "status": "healthy",
  "service": "XML Comparison Tool",
  "version": "1.0.0"
}
```

#### Compare XML Files

```
POST /api/compare
Content-Type: multipart/form-data

Parameters:
- file1: XML file (original)
- file2: XML file (modified)
```

**Response (Success):**

```json
{
  "success": true,
  "result_id": "a1b2c3d4",
  "data": {
    "original_xml": "<xml>...</xml>",
    "modified_xml": "<xml>...</xml>",
    "summary": {
      "added": 5,
      "removed": 2,
      "modified": 12
    },
    "differences": [
      {
        "type": "modified",
        "path": "/root/element/@attr",
        "old_value": "value1",
        "new_value": "value2"
      },
      {
        "type": "added",
        "path": "/root/newElement",
        "tag": "newElement",
        "attributes": {}
      }
    ]
  }
}
```

#### Download Report

```
GET /api/report/<result_id>?format=json

Query Parameters:
- format: "json" or "txt" (default: json)
```

Downloads comparison report in specified format.

#### Clear Result

```
DELETE /api/clear/<result_id>
```

Clears comparison result from server memory.

## Difference Types

### ADDED

Nodes present in File 2 but not File 1.

```json
{
  "type": "added",
  "path": "/root/newElement",
  "tag": "newElement",
  "attributes": { "id": "123" }
}
```

### REMOVED

Nodes present in File 1 but missing in File 2.

```json
{
  "type": "removed",
  "path": "/root/oldElement",
  "tag": "oldElement",
  "attributes": { "id": "456" }
}
```

### MODIFIED

Node exists in both files but value/attributes changed.

```json
{
  "type": "modified",
  "path": "/root/element/@version",
  "old_value": "1.0",
  "new_value": "2.0"
}
```

## Comparison Algorithm

### Step 1: XML Parsing

- Uses `lxml.etree` with streaming parser
- Handles large files without loading entire file into memory
- Robust error recovery for malformed XML

### Step 2: Tree Building

- Converts XML elements to tree node structure
- Preserves tag names, attributes, text content
- Maintains XPath for each node
- Recursively processes nested elements

### Step 3: Hash Generation

- Generates SHA256 hash for each subtree
- Combines: tag name + attributes + text + children hashes
- Enables quick comparison without deep traversal
- Detects identical subtrees instantly

### Step 4: Tree Comparison

- Compares hashes first for performance
- If hashes match, nodes are identical (skip deep comparison)
- For different nodes, compare:
  - Tag names
  - Attributes (additions, removals, changes)
  - Text content
  - Child node structure
  - Child node order

### Step 5: Difference Detection

- Tracks all modifications for each node
- Counts ADDED, REMOVED, MODIFIED changes
- Formats results in structured JSON
- Returns complete diff list with paths and values

## Performance Considerations

### Memory Efficiency

- **Streaming parsing:** Avoids loading entire XML into memory
- **Tree building:** Creates lightweight node objects
- **Hash-based comparison:** Skips unnecessary node comparisons

### Scalability

- Supports files with 100,000+ lines
- Handles deeply nested XML structures
- Efficient for both large and small files

### Optimization Tips

- Use on files up to 500MB (configurable)
- Process files with up to 10,000+ nested levels
- Backend timeout: 5 minutes (configurable)

## Configuration

### Backend (.env)

```env
# Flask
FLASK_ENV=development
SECRET_KEY=your-secret-key

# Server
HOST=0.0.0.0
PORT=5000

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5000

# Logging
LOG_LEVEL=INFO
```

### Frontend (.env)

```env
REACT_APP_API_URL=http://localhost:5000/api
```

## Usage Examples

### Example 1: Simple XML Comparison

**Original XML (file1.xml):**

```xml
<?xml version="1.0"?>
<organization>
  <department id="D001">
    <name>Engineering</name>
    <budget>500000</budget>
  </department>
</organization>
```

**Modified XML (file2.xml):**

```xml
<?xml version="1.0"?>
<organization>
  <department id="D001">
    <name>Engineering</name>
    <budget>600000</budget>
  </department>
  <department id="D002">
    <name>Sales</name>
    <budget>300000</budget>
  </department>
</organization>
```

**Expected Result:**

- 1 MODIFIED: budget value changed (500000 → 600000)
- 1 ADDED: new department D002

## Troubleshooting

### Backend won't start

```bash
# Check Python version
python --version

# Ensure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Try reinstalling dependencies
pip install -r requirements.txt --upgrade
```

### Frontend shows "Backend connection error"

- Ensure Flask backend is running on port 5000
- Check CORS configuration in backend `.env`
- Verify firewall isn't blocking localhost:5000

### Large file comparison times out

- Increase timeout in Flask app (default: 5 minutes)
- Check available system memory
- Consider splitting very large files

### Report download not working

- Ensure browser allows downloads
- Check browser console for errors
- Verify response format (JSON vs TXT)

## Security Considerations

⚠️ **Production Deployment:**

1. Set strong `SECRET_KEY` in `.env`
2. Configure CORS for specific domains only
3. Set `FLASK_ENV=production`
4. Use HTTPS in production
5. Implement authentication if needed
6. Set appropriate file size limits
7. Validate all file uploads
8. Implement rate limiting
9. Monitor server logs

## Dependencies

### Backend

- **Flask 2.3.2** - Web framework
- **flask-cors 4.0.0** - CORS handling
- **lxml 4.9.2** - XML parsing
- **Werkzeug 2.3.7** - WSGI utilities
- **python-dotenv 1.0.0** - Environment variables

### Frontend

- **React 18.2.0** - UI framework
- **axios 1.4.0** - HTTP client
- **bootstrap 5.3.0** - CSS framework
- **react-diff-viewer 3.1.1** - Diff visualization

## Development

### Running Tests (Backend)

```bash
# Add pytest to requirements.txt and run
pytest tests/
```

### Building for Production (Frontend)

```bash
cd frontend
npm run build
```

This creates an optimized production build in `frontend/build/`

## Deployment Options

### Docker Deployment

Create `Dockerfile` for both services and use Docker Compose.

### Cloud Platforms

- Heroku (with buildpacks)
- Azure App Service
- AWS EC2 / ECS
- Google Cloud Run
- Digital Ocean

### Local/On-Premises

- Run directly on Windows/Linux server
- Use systemd for service management
- Configure reverse proxy (nginx/Apache)

## License

MIT License - Free for personal and commercial use.

## Support

For issues, questions, or feature requests:

1. Check existing documentation
2. Review troubleshooting section
3. Create an issue in repository
4. Contact maintainers

## Roadmap

### Planned Features

- [ ] Batch comparison of multiple file pairs
- [ ] XML formatting and beautification
- [ ] Custom comparison rules/filters
- [ ] User authentication and accounts
- [ ] Comparison history/storage
- [ ] Advanced diff algorithms (Patience Diff)
- [ ] Dark mode UI
- [ ] REST API documentation (Swagger)
- [ ] WebSocket support for real-time updates

## Acknowledgments

Built with:

- React & React DOM
- Flask & Flask-CORS
- lxml for robust XML parsing
- react-diff-viewer for beautiful diff visualization

---

**Version:** 1.0.0  
**Last Updated:** March 2026  
**Status:** Production Ready ✅
"# xml2" 
