# Q&A with CSV/XLSX SQL Database

A streamlined chatbot that uses **Groq LLM** and **Langchain** to provide natural language Q&A capabilities for CSV and XLSX data stored in SQLite databases.

## Features:
- **Natural language queries** on CSV/XLSX data
- **Pre-processed data**: Convert CSV/XLSX files to SQL database once
- **Dynamic uploads**: Upload and query files during chat sessions
- **Intelligent SQL generation**: Automatically converts questions to SQL queries
- **Fast responses**: Powered by Groq's high-speed LLM

## Main Technologies:
- **Groq LLM**: Fast, cost-effective language model
- **Langchain**: SQL agents and query generation
- **SQLite**: Lightweight database storage
- **Gradio**: Modern web interface
- **Pandas**: Data processing and conversion

## Requirements:
- Python 3.8+
- Groq API credentials

## Installation:

1. **Clone and setup environment**:
```bash
git clone <repository>
cd Q&A-and-RAG-with-SQL-and-TabularData
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Get Groq API Key**:
   - Visit [console.groq.com](https://console.groq.com)
   - Sign up and create an API key

3. **Configure environment**:
   Create a `.env` file in the project root:
   ```bash
   GROQ_API_KEY=your_groq_api_key_here
   ```

## Usage:

### Option 1: Pre-process CSV/XLSX Files
1. **Place your files** in `data/csv_xlsx/` directory
2. **Run the preparation script**:
   ```bash
   python src/prepare_csv_xlsx_sqlitedb.py
   ```
3. **Start the application**:
   ```bash
   python src/app.py
   ```
4. **Ask questions** about your data in natural language

### Option 2: Dynamic File Upload
1. **Start the application**:
   ```bash
   python src/app.py
   ```
2. **Switch to "Process files"** mode
3. **Upload your CSV/XLSX files**
4. **Switch back to "Chat"** mode
5. **Ask questions** about your uploaded data

## Example Questions:
- "What is the average age in the dataset?"
- "Show me the top 10 records by sales"
- "How many records have missing values?"
- "What's the correlation between column A and column B?"
- "List all unique values in the category column"

## Project Structure:
```
├── src/
│   ├── app.py                    # Main Gradio application
│   ├── prepare_csv_xlsx_sqlitedb.py  # Data preparation script
│   └── utils/
│       ├── chatbot.py            # Core Q&A logic
│       ├── load_config.py        # Configuration management
│       ├── upload_file.py        # File upload processing
│       └── prepare_sqlitedb_from_csv_xlsx.py  # CSV/XLSX to SQL conversion
├── data/
│   ├── csv_xlsx/                 # Place CSV/XLSX files here
│   ├── csv_xlsx_sqldb.db         # Pre-processed database
│   └── uploaded_files_sqldb.db   # Dynamic uploads database
├── configs/
│   └── app_config.yml           # Application configuration
└── requirements.txt             # Python dependencies
```

## Configuration:
Edit `configs/app_config.yml` to customize:
- **Model**: Change Groq model (default: `llama3-8b-8192`)
- **Temperature**: Control response creativity (default: `0.0`)
- **Directories**: Modify file paths if needed

## Testing:
Run the test script to verify your setup:
```bash
python test_groq_integration.py
```

## Troubleshooting:

### Common Issues:
1. **"No database found"**: Run the preparation script or upload files
2. **API errors**: Verify your Groq API key is correct
3. **Import errors**: Ensure all dependencies are installed
4. **File format issues**: Ensure files are valid CSV or XLSX format

### Performance Tips:
- **Large files**: Consider preprocessing large datasets
- **Multiple files**: Each file becomes a separate table
- **Column names**: Use descriptive column names for better queries

## Benefits of This Approach:
- **Fast**: Groq provides 2-3x faster responses than OpenAI
- **Cost-effective**: Lower API costs
- **Simple**: No complex embeddings or vector databases
- **Flexible**: Works with any CSV/XLSX data
- **Intelligent**: Automatically generates appropriate SQL queries

## Key Frameworks:
- **Langchain**: [Documentation](https://python.langchain.com/)
- **Gradio**: [Documentation](https://www.gradio.app/)
- **Groq**: [Console](https://console.groq.com/)
- **SQLAlchemy**: [Documentation](https://www.sqlalchemy.org/)

---

**Ready to query your data with natural language! 🚀**