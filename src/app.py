import os
import tempfile
import json
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, UploadFile as FastAPIUploadFile, HTTPException, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, inspect, text

from utils.upload_file import UploadFile
from utils.chatbot import ChatBot
from utils.smart_visualizer import SmartVisualizer
from utils.load_config import LoadConfig

# Initialize FastAPI app
app = FastAPI(title="TNEA Chatbot API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper function to convert numpy types to Python types
def convert_numpy_types(obj):
    """Convert numpy types to Python native types for JSON serialization."""
    if obj is None:
        return None
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_numpy_types(item) for item in obj]
    elif pd.isna(obj):
        return None
    return obj

# Initialize config
try:
    APPCFG = LoadConfig()
    print("✅ Configuration loaded successfully")
except Exception as e:
    print(f"❌ Configuration failed: {e}")
    APPCFG = None

# Pydantic models for request/response
class ChatMessage(BaseModel):
    message: str
    history: List[List[str]] = []

class ChatResponse(BaseModel):
    reply: str
    history: List[List[str]]
    trace: Dict[str, Any]

class VisualizeRequest(BaseModel):
    question: str
    trace: Dict[str, Any]

class VisualizeResponse(BaseModel):
    figure: Optional[Dict] = None
    chart_data: Optional[List[Dict]] = None
    full_results: Optional[List[Dict]] = None
    sql: Optional[str] = None
    error: Optional[str] = None

class UploadResponse(BaseModel):
    message: str
    history: List[List[str]]

class ConfigResponse(BaseModel):
    model_name: str
    temperature: float
    directories: Dict[str, str]
    status: str

class TableInfo(BaseModel):
    name: str
    row_count: int
    columns: List[str]

class TablesResponse(BaseModel):
    tables: List[TableInfo]
    total_count: int

class DeleteTableRequest(BaseModel):
    table_name: str

class DeleteTableResponse(BaseModel):
    message: str
    success: bool

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "config_loaded": APPCFG is not None}

# Configuration endpoint
@app.get("/api/config", response_model=ConfigResponse)
async def get_config():
    if not APPCFG:
        raise HTTPException(status_code=500, detail="Configuration not loaded")
    
    return ConfigResponse(
        model_name=APPCFG.model_name,
        temperature=APPCFG.temperature,
        directories={
            "sql_db_search": APPCFG.sql_db_search_directory,
            "uploaded_files_sqldb": APPCFG.uploaded_files_sqldb_directory,
            "stored_csv_xlsx_sqldb": APPCFG.stored_csv_xlsx_sqldb_directory,
        },
        status="ready"
    )

# Chat endpoint
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatMessage):
    if not APPCFG:
        raise HTTPException(status_code=500, detail="Configuration not loaded")
    
    try:
        # Convert history format for ChatBot.respond
        chatbot_history = request.history.copy()
        
        # Call the existing ChatBot.respond method
        _, updated_history, trace = ChatBot.respond(
            chatbot=chatbot_history,
            message=request.message,
            app_functionality="Chat"
        )
        
        # Extract the reply from the last message in history
        reply = updated_history[-1][1] if updated_history else "No response generated"
        
        return ChatResponse(
            reply=reply,
            history=updated_history,
            trace=convert_numpy_types(trace or {})
        )
        
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")

# File upload endpoint
@app.post("/api/upload", response_model=UploadResponse)
async def upload_files(files: List[FastAPIUploadFile] = File(...)):
    if not APPCFG:
        raise HTTPException(status_code=500, detail="Configuration not loaded")
    
    try:
        # Save uploaded files to temporary directory
        temp_files = []
        original_filenames = []
        for file in files:
            if not file.filename.lower().endswith(('.csv', '.xlsx')):
                raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.filename}")
            
            # Store original filename
            original_filenames.append(file.filename)
            
            # Create temporary file
            suffix = os.path.splitext(file.filename)[1]
            temp_fd, temp_path = tempfile.mkstemp(suffix=suffix)
            os.close(temp_fd)
            
            # Write uploaded content to temp file
            with open(temp_path, "wb") as temp_file:
                content = await file.read()
                temp_file.write(content)
            
            temp_files.append(temp_path)
        
        # Process files using existing UploadFile class with original filenames
        chatbot_history = []
        _, updated_history = UploadFile.run_pipeline(
            files_dir=temp_files,
            chatbot=chatbot_history,
            chatbot_functionality="Process files",
            original_filenames=original_filenames
        )
        
        # Clean up temporary files
        for temp_path in temp_files:
            try:
                os.unlink(temp_path)
            except:
                pass
        
        message = updated_history[-1][1] if updated_history else "Files uploaded successfully"
        
        return UploadResponse(
            message=message,
            history=updated_history
        )
        
    except Exception as e:
        print(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

# List tables endpoint
@app.get("/api/tables", response_model=TablesResponse)
async def list_tables():
    """List all tables in the data.db database"""
    if not APPCFG:
        raise HTTPException(status_code=500, detail="Configuration not loaded")
    
    try:
        # Connect to tnea.db
        tnea_db_path = os.path.join(APPCFG.project_root, "data", "sql", "data.db")
        if not os.path.exists(tnea_db_path):
            return TablesResponse(tables=[], total_count=0)
        
        engine = create_engine(f"sqlite:///{tnea_db_path}")
        inspector = inspect(engine)
        table_names = inspector.get_table_names()
        
        tables = []
        for table_name in table_names:
            try:
                # Get row count
                with engine.connect() as conn:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                    row_count = result.scalar()
                
                # Get column names
                columns = inspector.get_columns(table_name)
                column_names = [col['name'] for col in columns]
                
                tables.append(TableInfo(
                    name=table_name,
                    row_count=row_count,
                    columns=column_names
                ))
            except Exception as e:
                print(f"Error getting info for table {table_name}: {e}")
                continue
        
        return TablesResponse(tables=tables, total_count=len(tables))
        
    except Exception as e:
        print(f"Error listing tables: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list tables: {str(e)}")

# Delete table endpoint
@app.delete("/api/tables/{table_name}", response_model=DeleteTableResponse)
async def delete_table(table_name: str):
    """Delete a table from the tnea.db database"""
    if not APPCFG:
        raise HTTPException(status_code=500, detail="Configuration not loaded")
    
    # Sanitize table name to prevent SQL injection
    table_name = "".join(c for c in table_name if c.isalnum() or c == "_")
    
    if not table_name:
        raise HTTPException(status_code=400, detail="Invalid table name")
    
    try:
        # Connect to tnea.db
        tnea_db_path = os.path.join(APPCFG.project_root, "data", "sql", "data.db")
        if not os.path.exists(tnea_db_path):
            raise HTTPException(status_code=404, detail="Database not found")
        
        engine = create_engine(f"sqlite:///{tnea_db_path}")
        
        # Check if table exists
        inspector = inspect(engine)
        if table_name not in inspector.get_table_names():
            raise HTTPException(status_code=404, detail=f"Table '{table_name}' not found")
        
        # Drop the table
        with engine.connect() as conn:
            conn.execute(text(f"DROP TABLE {table_name}"))
            conn.commit()
        
        return DeleteTableResponse(
            message=f"Table '{table_name}' deleted successfully",
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting table {table_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete table: {str(e)}")

# Visualization endpoint
@app.post("/api/visualize")
async def visualize(request: VisualizeRequest):
    if not APPCFG:
        raise HTTPException(status_code=500, detail="Configuration not loaded")
    
    try:
        # Use SmartVisualizer to create visualization from trace
        fig, full_df, sql = SmartVisualizer.visualize_from_trace(
            question=request.question,
            trace=request.trace
        )
        
        # Prepare response data with proper serialization
        response_data = {
            "figure": None,
            "chart_data": None,
            "full_results": None,
            "sql": sql,
            "error": None
        }
        
        if fig:
            try:
                figure_json = fig.to_plotly_json()
                response_data["figure"] = convert_numpy_types(figure_json)
            except Exception as fig_error:
                print(f"Figure serialization error: {fig_error}")
                response_data["error"] = "Chart generation failed"
        
        if full_df is not None and not full_df.empty:
            try:
                # Prepare chart data (limited for visualization)
                selection = SmartVisualizer.smart_column_selection(full_df, request.question, sql)
                chart_df = SmartVisualizer.prepare_data_for_visualization(full_df.copy(), selection)
                
                # Convert DataFrames to records and handle numpy types
                if not chart_df.empty:
                    chart_data_raw = chart_df.to_dict('records')
                    response_data["chart_data"] = convert_numpy_types(chart_data_raw)
                
                # Full results with conversion
                full_results_raw = full_df.head(1000).to_dict('records')
                response_data["full_results"] = convert_numpy_types(full_results_raw)
                
            except Exception as data_error:
                print(f"Data serialization error: {data_error}")
                response_data["error"] = "Data processing failed"
        
        return JSONResponse(content=response_data)
        
    except Exception as e:
        print(f"Visualization error: {e}")
        return JSONResponse(content={
            "figure": None,
            "chart_data": None,
            "full_results": None,
            "sql": None,
            "error": f"Visualization failed: {str(e)}"
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
