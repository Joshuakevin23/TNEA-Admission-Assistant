import os
from typing import List, Tuple, Dict, Any
from utils.load_config import LoadConfig
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from sqlalchemy import create_engine
from dotenv import load_dotenv
from utils.smart_visualizer import SmartVisualizer
import pandas as pd

load_dotenv()  # load from .env

APPCFG = LoadConfig()


class ChatBot:
    """
    A ChatBot class for Q&A with SQL databases sourced from:
    - user-provided SQLite .db placed in data/sql
    - dynamically uploaded CSV/XLSX converted to SQLite
    - pre-processed CSV/XLSX SQLite database
    """
    @staticmethod
    def respond(chatbot: List, message: str, app_functionality: str) -> Tuple:
        """
        Respond to a message using SQL database Q&A functionality.

        Selection priority:
        1) Any .db file under data/sql
        2) uploaded_files_sqldb.db
        3) csv_xlsx_sqldb.db
        """
        if app_functionality == "Chat":
            db = None
            # Debug: show resolved directories and contents
            try:
                print("[DEBUG] sql_db_search_directory:", APPCFG.sql_db_search_directory)
                if os.path.isdir(APPCFG.sql_db_search_directory):
                    try:
                        print("[DEBUG] data/sql contents:", os.listdir(APPCFG.sql_db_search_directory))
                    except Exception as e:
                        print("[DEBUG] Could not list data/sql:", e)
                else:
                    print("[DEBUG] data/sql directory does not exist")
                print("[DEBUG] uploaded_files_sqldb_directory:", APPCFG.uploaded_files_sqldb_directory,
                      "exists=", os.path.exists(APPCFG.uploaded_files_sqldb_directory))
                print("[DEBUG] stored_csv_xlsx_sqldb_directory:", APPCFG.stored_csv_xlsx_sqldb_directory,
                      "exists=", os.path.exists(APPCFG.stored_csv_xlsx_sqldb_directory))
            except Exception as e:
                print("[DEBUG] Directory debug failed:", e)
            # 1) Look for any .db file in data/sql
            if os.path.isdir(APPCFG.sql_db_search_directory):
                for name in os.listdir(APPCFG.sql_db_search_directory):
                    if name.lower().endswith(".db"):
                        db_path = os.path.join(APPCFG.sql_db_search_directory, name)
                        if os.path.isfile(db_path):
                            engine = create_engine(f"sqlite:///{db_path}")
                            db = SQLDatabase(engine=engine)
                            print(f"Using user-provided DB: {db_path}")
                            break

            # 2) Fallback to uploaded files DB
            if db is None and os.path.exists(APPCFG.uploaded_files_sqldb_directory):
                engine = create_engine(f"sqlite:///{APPCFG.uploaded_files_sqldb_directory}")
                db = SQLDatabase(engine=engine)
                print("Using uploaded files database")

            # 3) Fallback to stored CSV/XLSX DB
            if db is None and os.path.exists(APPCFG.stored_csv_xlsx_sqldb_directory):
                engine = create_engine(f"sqlite:///{APPCFG.stored_csv_xlsx_sqldb_directory}")
                db = SQLDatabase(engine=engine)
                print("Using stored CSV/XLSX database")

            if db is None:
                chatbot.append((message, "No SQL database found. Place your .db in data/sql, upload files, or run the preparation script."))
                return "", chatbot, {}

            print(f"Database dialect: {db.dialect}")
            print(f"Available tables: {db.get_usable_table_names()}")
            
            # Enhanced prompt to require JSON metadata for visualization
            enhanced_prompt = f"""
            {message}
            
            IMPORTANT: After providing your answer, include a JSON block with visualization metadata:
            {{
                "chart_type": "bar|line|scatter|pie",
                "x_column": "column_name_for_x_axis",
                "y_column": "column_name_for_y_axis",
                "title": "Chart title"
            }}
            
            Only include this JSON if your SQL query returns data suitable for visualization.
            """
            
            # Get LLM via lazy loading
            groq_client, langchain_llm = APPCFG.get_groq_clients()
            agent_executor = create_sql_agent(langchain_llm, db=db, agent_type="openai-tools", verbose=True)
            # Try to force returning intermediate steps for trace-aware visualization
            try:
                if hasattr(agent_executor, "return_intermediate_steps"):
                    setattr(agent_executor, "return_intermediate_steps", True)
            except Exception:
                pass
            
            trace: Dict[str, Any] = {}
            try:
                # Some runtimes accept a config dict as second arg; fall back to simple invoke
                try:
                    raw = agent_executor.invoke({"input": enhanced_prompt}, config={"return_intermediate_steps": True})
                except Exception:
                    raw = agent_executor.invoke({"input": enhanced_prompt})
                response = raw.get("output", raw)
                
                # Capture intermediate steps for visualization
                intermediate = raw.get("intermediate_steps")
                if intermediate:
                    serialized_steps = []
                    for step in intermediate:
                        try:
                            action, observation = step
                            step_data = {
                                "tool": getattr(action, "tool", None),
                                "tool_input": getattr(action, "tool_input", None),
                                "log": getattr(action, "log", None),
                                "observation": str(observation),
                            }
                            # Debug: print step data to see what we're getting
                            print(f"[DEBUG] Step tool: {step_data['tool']}")
                            if step_data['tool_input']:
                                print(f"[DEBUG] Tool input: {step_data['tool_input']}")
                            serialized_steps.append(step_data)
                        except Exception as e:
                            print(f"[DEBUG] Error processing step: {e}")
                            serialized_steps.append({"raw_step": str(step)})
                    trace["intermediate_steps"] = serialized_steps
                    print(f"[DEBUG] Total steps captured: {len(serialized_steps)}")
                else:
                    print("[DEBUG] No intermediate steps found in agent response")
                    print(f"[DEBUG] Available keys in raw: {list(raw.keys()) if raw else 'None'}")

                # Extract visualization metadata from response
                import json
                import re
                viz_metadata = None
                try:
                    # Look for JSON block in response with more comprehensive pattern
                    json_patterns = [
                        r'\{[^{}]*"chart_type"[^{}]*\}',  # Original pattern
                        r'\{[\s\S]*?"chart_type"[\s\S]*?\}',  # More flexible with newlines
                        r'```json\s*\{[\s\S]*?"chart_type"[\s\S]*?\}\s*```',  # JSON code blocks
                        r'```\s*\{[\s\S]*?"chart_type"[\s\S]*?\}\s*```'  # Generic code blocks
                    ]
                    
                    for pattern in json_patterns:
                        json_match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
                        if json_match:
                            json_text = json_match.group()
                            # Extract just the JSON part if it's in a code block
                            json_only = re.search(r'\{[\s\S]*?\}', json_text)
                            if json_only:
                                try:
                                    viz_metadata = json.loads(json_only.group())
                                    trace["viz_metadata"] = viz_metadata
                                    print(f"Extracted visualization metadata: {viz_metadata}")
                                    
                                    # Remove the entire matched block from response
                                    response = response.replace(json_match.group(), '')
                                    break
                                except json.JSONDecodeError:
                                    continue
                    
                    # Clean up any extra whitespace or newlines left behind
                    response = re.sub(r'\n\s*\n\s*\n+', '\n\n', response)
                    response = re.sub(r'^\s*\n+', '', response)  # Remove leading newlines
                    response = re.sub(r'\n+\s*$', '', response)  # Remove trailing newlines
                    response = response.strip()
                    
                except Exception as e:
                    print(f"Could not parse visualization metadata: {e}")
                
                # After processing steps, extract the final SQL and add it to the trace
                final_sql = SmartVisualizer.extract_sql_from_trace(trace)
                if final_sql:
                    trace["final_sql"] = final_sql
                    print(f"Extracted final SQL for trace: {final_sql}")
                    
                    # Compute total row count by removing LIMIT/TOP/FETCH and re-running the SQL
                    try:
                        sql_no_limit = final_sql
                        # strip LIMIT ...
                        import re
                        sql_no_limit = re.sub(r"\s+limit\s+\d+\s*$", "", sql_no_limit, flags=re.IGNORECASE)
                        # strip FETCH FIRST N ROWS ONLY (ANSI)
                        sql_no_limit = re.sub(r"\s+fetch\s+first\s+\d+\s+rows\s+only\s*$", "", sql_no_limit, flags=re.IGNORECASE)
                        # strip TOP N (T-SQL style)
                        sql_no_limit = re.sub(r"\btop\s+\d+\s+", "", sql_no_limit, flags=re.IGNORECASE)

                        full_df = pd.read_sql_query(sql_no_limit, engine)
                        total_rows = len(full_df)
                        trace["row_count"] = total_rows

                        # If the agent applied a LIMIT, add a clear note in the chat response
                        m = re.search(r"limit\s+(\d+)", final_sql, flags=re.IGNORECASE)
                        if m and total_rows is not None:
                            shown_n = int(m.group(1))
                            response = (
                                f"{response}\n\nNote: Showing first {shown_n} rows out of {total_rows}. "
                                "See ‘Visualization & Data → Full Results’ for the complete list."
                            )
                    except Exception as e:
                        # Non-fatal: keep going without the note
                        print(f"Row count calculation failed: {e}")
                     
            except Exception as e:
                response = f"Error processing your question: {str(e)}"
                trace = {"error": str(e)}

            chatbot.append((message, response))
            return "", chatbot, trace
        else:
            return "", chatbot, {}
