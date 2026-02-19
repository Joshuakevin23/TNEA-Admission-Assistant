# CSV Chatbot

An intelligent chatbot that uses **Groq LLM** and **Langchain** to provide natural language Q&A capabilities for CSV and XLSX data with interactive visualizations.

## ✨ Features

- **🤖 Natural Language Queries** - Ask questions about your data in plain English
- **📊 Interactive Visualizations** - Automatic chart generation with Plotly
- **📁 Dynamic File Upload** - Upload CSV/XLSX files during chat sessions
- **⚡ Fast Responses** - Powered by Groq's high-speed LLM
- **🎯 Smart SQL Generation** - Automatically converts questions to SQL queries
- **💻 Modern Web Interface** - Built with React and FastAPI

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Groq LLM** - Fast, cost-effective language model
- **Langchain** - SQL agents and query generation
- **SQLite** - Lightweight database storage
- **Pandas** - Data processing and conversion
- **Plotly** - Chart generation

### Frontend
- **React 18** - Modern UI framework
- **Vite** - Fast development server
- **Axios** - HTTP client
- **Plotly.js** - Interactive charts
- **React Markdown** - Rich text display

## 📋 Requirements

- Python 3.8+
- Node.js 16+
- Groq API credentials

## 🚀 Quick Start

### 1. Clone and Setup
```bash
git clone https://github.com/yourusername/csv-chatbot.git
cd csv-chatbot
```

### 2. Backend Setup
```bash
# Create virtual environment
python -m venv venv
# On Windows: venv\Scripts\activate
# On Mac/Linux: source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your Groq API key
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Configure frontend (optional)
cp .env.local.example .env.local
```

### 4. Start the Application

**Backend (Terminal 1):**
```bash
cd ..  # Back to project root
python src/app.py
```
Backend runs on: **http://localhost:8000**

**Frontend (Terminal 2):**
```bash
cd frontend
npm run dev
```
Frontend runs on: **http://localhost:3000**

## 🔧 Configuration

### Get Groq API Key
1. Visit [console.groq.com](https://console.groq.com)
2. Sign up and create an API key
3. Add it to your `.env` file:
   ```bash
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL_NAME=llama3-8b-8192
   ```

### App Configuration
Edit `configs/app_config.yml` to customize:
- **Model**: Change Groq model
- **Temperature**: Control response creativity
- **Directories**: Modify file paths

## 📖 Usage

### 1. **Upload Files**
- Click the upload button in the web interface
- Select CSV or XLSX files
- Files are automatically converted to database tables

### 2. **Ask Questions**
- Type questions in natural language
- Examples:
  - "What's on the table?"
  - "Show me top 10 records by sales"
  - "What's the average rating?"
  - "How many records are there?"

### 3. **View Visualizations**
- Charts are automatically generated based on your query
- Switch between Chart, Data, SQL, and Config tabs
- Download charts and data

## 🎯 Example Queries

```bash
# Basic queries
"What's on the table?"
"How many records are there?"
"Show me the first 10 rows"

# Analysis queries
"What's the average rating?"
"What's the highest price?"
"Count records by category"

# Complex queries
"Show me top 5 books by rating"
"Find records with rating above 4.5"
"What's the correlation between price and rating?"
```

## 📁 Project Structure

```
csv-chatbot/
├── src/
│   ├── app.py                    # FastAPI server
│   └── utils/
│       ├── chatbot.py            # SQL agent with Groq
│       ├── smart_visualizer.py   # Chart generation
│       ├── upload_file.py        # File processing
│       └── load_config.py        # Configuration
├── frontend/
│   ├── src/
│   │   ├── App.jsx               # Main React app
│   │   ├── components/
│   │   │   ├── ChatWindow.jsx    # Chat interface
│   │   │   └── VisualizationPanel.jsx  # Charts & data
│   │   └── api/
│   │       └── client.js         # API client
│   └── package.json
├── data/
│   └── sql/                      # Database files
├── configs/
│   └── app_config.yml           # App configuration
├── requirements.txt              # Python dependencies
└── .env                         # Environment variables
```

## 🔌 API Endpoints

- `GET /health` - Health check
- `GET /api/config` - System configuration
- `POST /api/chat` - Natural language chat
- `POST /api/chat/simple` - Simplified chat response
- `POST /api/upload` - File upload
- `POST /api/visualize` - Chart generation
- `GET /api/tables` - List database tables
- `DELETE /api/tables/{name}` - Delete table

## 🐛 Troubleshooting

### Common Issues
1. **"No database found"** - Upload files first or check data directory
2. **API errors** - Verify your Groq API key in `.env`
3. **Import errors** - Ensure all dependencies are installed
4. **CORS errors** - Make sure backend is running on port 8000

### Performance Tips
- **Large files** - Consider preprocessing datasets >100MB
- **Multiple files** - Each file becomes a separate table
- **Column names** - Use descriptive names for better queries

## 🌟 Benefits

- **Fast** - Groq provides 2-3x faster responses than OpenAI
- **Cost-effective** - Lower API costs
- **Simple** - No complex embeddings or vector databases
- **Flexible** - Works with any CSV/XLSX data
- **Interactive** - Rich visualizations and charts
- **Modern** - Clean React interface with real-time updates

## 📚 Key Frameworks

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://reactjs.org/) - User interface library
- [Langchain](https://python.langchain.com/) - LLM application framework
- [Groq](https://console.groq.com/) - Fast inference platform
- [Plotly](https://plotly.com/) - Interactive visualization library

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Ready to analyze your data with natural language! 🚀**