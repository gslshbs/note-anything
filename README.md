# Note Anything - Personal AI Notes System

A comprehensive personal note-taking system powered by AI, supporting text, images, audio, and location data with intelligent search and retrieval capabilities.

## Features

- **Multi-modal Content Support**: Text, images, videos, and audio recording
- **Location Integration**: GPS coordinates and location-based notes
- **AI-Powered Analysis**: Automatic content analysis and structured information extraction
- **Vector Search**: Semantic search using ChromaDB for intelligent note retrieval
- **Knowledge Base Management**: Multiple knowledge bases with easy switching
- **LLM Integration**: Support for various LLM providers (OpenAI, local models)
- **Real-time Search**: Instant query results with relevant note references
- **Media Management**: Automatic media file handling and preview
- **Voice Input**: Speech-to-text functionality for hands-free note taking

## Technology Stack

### Backend
- **Python 3.10+** - Core backend language
- **FastAPI** - Modern web framework for APIs
- **SQLite** - Lightweight database for metadata storage
- **ChromaDB** - Vector database for semantic search
- **OpenAI API** - LLM integration for content analysis
- **PIL/Pillow** - Image processing
- **pytest** - Testing framework

### Frontend
- **React 18** - Modern UI framework
- **Material-UI (MUI)** - Component library
- **JavaScript ES6+** - Frontend logic
- **HTML5 Media APIs** - Audio/video recording
- **Geolocation API** - Location services
- **Jest** - Testing framework

## Prerequisites

- **Python 3.10 or higher**
- **Node.js 16 or higher**
- **npm or yarn**

## Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd note_anything
```

### 2. Run the Setup Script
```bash
chmod +x start.sh
./start.sh
```

The setup script will:
- Check for Python and Node.js installations
- Create a Python virtual environment
- Install backend dependencies
- Install frontend dependencies
- Create necessary directories
- Generate environment configuration file
- Build the frontend
- Start the backend service

### 3. Configure API Keys
Edit `backend/.env` file and add your LLM API key:
```env
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_NAME=gpt-3.5-turbo
VISION_MODEL_NAME=gpt-4-vision-preview
LLM_API_KEY=your-actual-api-key-here
```

### 4. Access the Application
Open your browser and navigate to: `http://localhost:8000`

## Manual Installation

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install
npm run build
```

### Start Services
```bash
# Backend (from backend directory)
python main.py

# Frontend development server (optional, from frontend directory)
npm start
```

## Project Structure

```
note_anything/
├── backend/                 # Python backend
│   ├── main.py             # FastAPI application entry point
│   ├── agent.py            # AI agent for content analysis
│   ├── rag.py              # RAG (Retrieval-Augmented Generation) manager
│   ├── database_sqlite.py  # SQLite database manager
│   ├── config.py           # Configuration management
│   ├── media/              # Uploaded media files
│   ├── chroma_db/          # ChromaDB vector database
│   ├── tests/              # Backend tests
│   └── requirements.txt    # Python dependencies
├── frontend/               # React frontend
│   ├── src/
│   │   ├── App.js          # Main application component
│   │   ├── components/     # React components
│   │   └── __tests__/      # Frontend tests
│   ├── public/             # Static files
│   └── package.json        # Node.js dependencies
├── test/                   # Integration tests
├── start.sh               # Setup and start script
├── docker-compose.yml     # Docker configuration
└── README.md              # This file
```

## API Endpoints

### Knowledge Base Management
- `GET /api/knowledge-bases` - List all knowledge bases
- `POST /api/knowledge-bases` - Create new knowledge base
- `DELETE /api/knowledge-bases/{kb_id}` - Delete knowledge base
- `POST /api/knowledge-bases/switch` - Switch active knowledge base

### Knowledge Entries
- `POST /api/knowledge` - Add new knowledge entry
- `GET /api/knowledge` - List knowledge entries
- `PUT /api/knowledge/{entry_id}` - Update knowledge entry
- `DELETE /api/knowledge/{entry_id}` - Delete knowledge entry

### Search and Query
- `POST /api/query` - Query knowledge base with AI response
- `GET /api/search` - Search knowledge entries

### Configuration
- `GET /api/config` - Get LLM configuration
- `POST /api/config` - Update LLM configuration

### Media
- `GET /media/{filename}` - Serve media files

## Usage Guide

### Adding Notes
1. Select or create a knowledge base
2. Enter your note content in the text area
3. Optionally add location information or coordinates
4. Upload images, videos, or record audio
5. Click "Save Record" to store the note

### Voice Input
1. Click the "Voice Input" button
2. Speak your note content
3. Click "Stop Recording" when finished
4. The transcribed text will appear in the content field

### Querying Notes
1. Enter your question in the query field
2. Click the send button
3. View AI-generated responses with relevant note references
4. Click on reference images/videos to view media content

### Knowledge Base Management
- Use the dropdown to switch between knowledge bases
- Click "Create Knowledge Base" to add new collections
- Access "Knowledge Entry Management" to view and edit notes
- Configure LLM settings through the settings button

## Testing

### Run Backend Tests
```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### Run Integration Tests
```bash
cd test
chmod +x run_tests.sh
./run_tests.sh
```

## Docker Deployment

```bash
docker-compose up -d
```

This will start both frontend and backend services in containers.

## Configuration Options

### Environment Variables
- `LLM_BASE_URL` - Base URL for LLM API
- `LLM_MODEL_NAME` - Model name for text processing
- `VISION_MODEL_NAME` - Model name for image analysis
- `LLM_API_KEY` - API key for LLM service

### Database Configuration
- SQLite database: `note_anything.db`
- ChromaDB vector store: `chroma_db/` directory
- Media files: `backend/media/` directory

## Troubleshooting

### Common Issues

1. **Python/Node.js not found**
   - Ensure Python 3.10+ and Node.js 16+ are installed
   - Add them to your system PATH

2. **API key errors**
   - Verify your LLM API key is correctly set in `.env`
   - Check API key permissions and quotas

3. **Media upload issues**
   - Ensure `backend/media/` directory exists and is writable
   - Check file size limits and supported formats

4. **Database connection errors**
   - Verify SQLite database permissions
   - Check ChromaDB directory permissions

### Logs and Debugging
- Backend logs are displayed in the terminal
- Frontend development logs available in browser console
- Test results saved in `test_results/` directory

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review existing GitHub issues
3. Create a new issue with detailed information
4. Include logs and system information

## Roadmap

- [ ] Mobile app support
- [ ] Real-time collaboration
- [ ] Advanced search filters
- [ ] Export/import functionality
- [ ] Plugin system for extensions
- [ ] Multi-language support
- [ ] Cloud storage integration