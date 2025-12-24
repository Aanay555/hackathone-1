# AI-Powered Robotics Textbook

A comprehensive, AI-powered textbook generation system for robotics education with multilingual support, RAG-based content retrieval, and intelligent chapter generation.

## Project Overview

This project provides a full-stack platform for generating, managing, and delivering AI-powered robotics educational content. It features:

- **5 Complete Chapters** covering fundamental robotics topics
- **Docusaurus-based Documentation Site** for easy content browsing
- **FastAPI Backend** for content management and API services
- **Multilingual Support** (English and Urdu with RTL support)
- **RAG (Retrieval-Augmented Generation)** for intelligent content retrieval
- **LLM Integration** using Claude API for content generation

## Project Structure

```
bookhackthone1/
├── docs/                          # Docusaurus documentation source
│   ├── intro.md                  # Introduction page
│   ├── 01-introduction-to-robot-kinematics.md
│   ├── 02-motion-planning-and-collision-avoidance.md
│   ├── 03-sensor-technology-and-fusion.md
│   ├── 04-control-systems-for-robotic-manipulators.md
│   └── 05-artificial-intelligence-in-robotics.md
├── docs/chapters/                # Original chapter files
├── backend/                       # FastAPI backend application
│   ├── src/textbook_agent/       # Main application code
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── auth/                # Authentication module
│   │   ├── core/                # Core functionality
│   │   ├── db/                  # Database management
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # Business logic services
│   │   └── utils/               # Utility functions
│   ├── pyproject.toml           # Python project configuration
│   ├── requirements.txt         # Python dependencies
│   └── tests/                   # Test suite
├── frontend/                     # Next.js frontend (optional)
├── docusaurus.config.js         # Docusaurus configuration
├── sidebars.js                  # Documentation sidebar config
├── package.json                 # NPM dependencies
├── .env                         # Environment configuration
└── docker-compose.yml           # Docker services configuration
```

## Chapters Included

1. **Introduction to Robot Kinematics** - Fundamentals of robot kinematics including Denavit-Hartenberg convention and forward kinematics
2. **Motion Planning and Collision Avoidance** - Path planning algorithms and collision detection strategies
3. **Sensor Technology and Fusion** - Sensor types and sensor fusion techniques for robotic perception
4. **Control Systems for Robotic Manipulators** - Control theory and algorithms for precise robot movements
5. **Artificial Intelligence in Robotics** - Machine learning and AI applications in robotics

## Getting Started

### Prerequisites

- **Python 3.11+** - For backend services
- **Node.js 20+** - For Docusaurus documentation
- **pip** - Python package manager
- **npm** - Node package manager

### Quick Start

1. **Install Dependencies**

   ```bash
   # Install Python backend dependencies
   pip install fastapi uvicorn pydantic python-dotenv qdrant-client redis anthropic

   # Install NPM dependencies for Docusaurus
   npm install
   ```

2. **Build Docusaurus Site**

   ```bash
   npm run build
   ```

3. **Start Development Server**

   ```bash
   npm start
   ```

   The documentation site will be available at: **http://localhost:3000/**

4. **View Chapters**

   - **English**: http://localhost:3000/chapters/
   - **Urdu**: http://localhost:3000/ur/chapters/

### Backend Configuration

The backend requires several environment variables. See `.env` for configuration details:

```bash
# LLM Configuration
CLAUDE_API_KEY=your-key-here
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/textbook_gen

# Vector Database
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION_NAME=robotics_textbooks

# Cache
REDIS_URL=redis://localhost:6379/0
```

## Available Commands

### Docusaurus Commands

```bash
# Start development server
npm start

# Build for production
npm run build

# Serve production build locally
npm run serve

# Clear Docusaurus cache
npm run clear
```

### Python Backend Commands

```bash
# Install with development dependencies
pip install -e backend[dev]

# Run tests
pytest backend/tests/

# Format code
black backend/src/

# Lint code
flake8 backend/src/
```

## Features

### 1. Documentation Site
- Built with Docusaurus 3.x
- Responsive design with dark/light mode support
- Sidebar navigation for easy chapter access
- Bilingual support (English & Urdu)
- RTL layout support for Urdu content

### 2. Content Structure
Each chapter includes:
- **Metadata**: Title, topic, difficulty level, prerequisites
- **Learning Objectives**: Clear learning goals
- **Content Sections**: Structured educational material
- **References**: Academic sources and citations
- **Quality Metrics**: Content quality scores

### 3. Multilingual Support
- **English**: Default language (LTR)
- **Urdu**: Translated with RTL layout (اردو)
- Language switcher in navigation bar

### 4. Chapter Metadata
Each chapter includes structured metadata:
```yaml
title: Chapter Title
topic: Topic Area
difficulty: beginner|intermediate|advanced
prerequisites:
  - Topic 1
  - Topic 2
learning_objectives:
  - Objective 1
  - Objective 2
content_types:
  - prose
  - equations
estimated_read_time: "15 minutes"
keywords:
  - keyword1
  - keyword2
quality_score: 88
```

## Development Workflow

1. **Adding New Chapters**
   - Create markdown file in `docs/` directory
   - Add chapter ID to `sidebars.js`
   - Include proper metadata in YAML frontmatter
   - Run `npm start` to preview

2. **Updating Existing Chapters**
   - Edit markdown files in `docs/chapters/` (original) or `docs/` (live)
   - Changes are reflected immediately in development server
   - Build with `npm run build` for production

3. **Configuration Updates**
   - Sidebar changes: `sidebars.js`
   - Site configuration: `docusaurus.config.js`
   - Navigation/footer: `docusaurus.config.js` (themeConfig)

## Technology Stack

### Frontend/Documentation
- **Docusaurus 3.x** - Static site generation
- **React 18** - UI components
- **Prism React Renderer** - Code syntax highlighting
- **MDX** - Markdown with React components

### Backend
- **FastAPI** - Async web framework
- **SQLAlchemy 2.0** - ORM and database management
- **Pydantic** - Data validation
- **Qdrant** - Vector database for embeddings
- **Redis** - Caching and session management
- **PostgreSQL** - Primary database (recommended)

### AI/ML
- **Anthropic Claude API** - LLM for content generation
- **LangChain** - LLM orchestration
- **Qdrant Client** - Vector database integration

## API Endpoints

The backend API provides the following endpoints:

### Health & Info
- `GET /` - Root endpoint
- `GET /health` - Health check

### Chapters
- `GET /api/chapters` - List all chapters
- `GET /api/chapters/{chapter_id}` - Get specific chapter
- `GET /api/chapters/{chapter_id}/raw` - Download chapter as markdown

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `POST /api/auth/refresh` - Refresh token

### Chat/RAG
- `POST /api/chat/message` - Send chat message
- `GET /api/chat/history` - Get chat history

## Troubleshooting

### Docusaurus Build Errors

**Error: "Cannot find module"**
- Ensure all dependencies are installed: `npm install`
- Clear cache: `npm run clear`
- Rebuild: `npm run build`

**Error: "Invalid sidebar document ids"**
- Check that chapter filenames in `sidebars.js` match actual files in `docs/`
- Ensure IDs use correct naming (without numbering prefix)

### Backend Issues

**Port Already in Use**
- Change port in `.env`: `BACKEND_PORT=8001`
- Or kill existing process: `lsof -ti:8000 | xargs kill -9`

**Database Connection Error**
- Verify `DATABASE_URL` in `.env`
- Ensure PostgreSQL is running
- Check credentials and permissions

## Performance Considerations

### Content Delivery
- Static site hosting recommended for documentation
- CDN integration for global distribution
- Build sizes optimized with Docusaurus

### Backend Optimization
- Connection pooling for databases
- Redis caching for frequently accessed content
- Async operations for I/O operations

## Security

### Best Practices
- Keep `.env` file secret (never commit)
- Use strong `SECRET_KEY` for production
- Enable HTTPS in production
- Implement rate limiting for API endpoints
- Validate all user inputs

### Environment Variables
- `CLAUDE_API_KEY` - Keep secure, use environment variables
- `SECRET_KEY` - Generate strong random key for production
- `DATABASE_URL` - Use secure credentials

## Deployment

### Docker Deployment
```bash
# Build Docker image
docker build -t robotics-textbook .

# Run container
docker run -p 8000:8000 robotics-textbook
```

### Docker Compose
```bash
# Start all services
docker-compose up -d

# Stop services
docker-compose down
```

## Monitoring & Logging

### Application Logs
- Backend logs to console with configurable levels
- Logs include service initialization and errors
- Health endpoints for monitoring

### Metrics
- Request/response times
- Database connection pool status
- Cache hit/miss rates

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section

## Acknowledgments

- Robotics research papers and textbooks referenced in chapters
- Docusaurus community for excellent documentation tooling
- FastAPI team for outstanding Python web framework
- Claude API for LLM capabilities

## Project Status

✅ **Completed**
- All 5 core chapters implemented
- Docusaurus documentation site built and running
- Backend framework configured
- Environment variables setup
- Project cleanup and organization

🔄 **Ready for Development**
- Backend API endpoints ready for implementation
- Database schema prepared
- Authentication framework ready
- RAG service structure in place

📋 **Next Steps**
- Implement RAG content indexing
- Deploy backend services
- Set up frontend application
- Configure CI/CD pipeline
- Add automated testing

---

**Last Updated**: December 20, 2025
**Project Version**: 0.1.0
**Status**: Active Development
