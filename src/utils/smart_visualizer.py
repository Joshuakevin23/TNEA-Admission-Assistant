import os
import re
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, Dict, List, Tuple, Any
from sqlalchemy import create_engine, inspect
from utils.load_config import LoadConfig

APPCFG = LoadConfig()

class SmartVisualizer:
    """
    Intelligent visualization system that uses SQL agent traces for smart column selection
    and context-aware chart generation.
    """
    
    @staticmethod
    def get_database_engine():
        """Get the same database engine used by ChatBot."""
        engine = None
        
        # 1) Look for any .db file in data/sql
        if os.path.isdir(APPCFG.sql_db_search_directory):
            for name in os.listdir(APPCFG.sql_db_search_directory):
                if name.lower().endswith(".db"):
                    db_path = os.path.join(APPCFG.sql_db_search_directory, name)
                    if os.path.isfile(db_path):
                        engine = create_engine(f"sqlite:///{db_path}")
                        break

        # 2) Fallback to uploaded files DB
        if engine is None and os.path.exists(APPCFG.uploaded_files_sqldb_directory):
            engine = create_engine(f"sqlite:///{APPCFG.uploaded_files_sqldb_directory}")

        # 3) Fallback to stored CSV/XLSX DB
        if engine is None and os.path.exists(APPCFG.stored_csv_xlsx_sqldb_directory):
            engine = create_engine(f"sqlite:///{APPCFG.stored_csv_xlsx_sqldb_directory}")
            
        return engine

    @staticmethod
    def extract_sql_from_trace(trace: Dict[str, Any]) -> Optional[str]:
        """Extract the final SQL query from agent trace. Searches tool_input, log, and observation."""
        if not trace or not isinstance(trace, dict):
            print("[DEBUG] Trace is empty or not a dict")
            return None
            
        # First check if final_sql is already set
        if 'final_sql' in trace:
            print(f"[DEBUG] Found final_sql in trace: {trace['final_sql']}")
            return trace['final_sql']
            
        steps = trace.get('intermediate_steps', [])
        if not steps:
            print("[DEBUG] No intermediate_steps in trace")
            return None
            
        print(f"[DEBUG] Searching {len(steps)} steps for SQL")
            
        # Search from last to first for SQL queries
        for i, step in enumerate(reversed(steps)):
            if not isinstance(step, dict):
                continue
                
            print(f"[DEBUG] Checking step {len(steps)-i}: {step.get('tool', 'unknown tool')}")
                
            # Check tool_input for SQL
            tool_input = step.get('tool_input')
            if isinstance(tool_input, dict):
                # common keys that may hold SQL
                for key in ['query', 'tool_input', 'input', 'sql']:
                    query = tool_input.get(key, '')
                    if isinstance(query, str):
                        found = SmartVisualizer._find_sql_in_text(query)
                        if found:
                            print(f"[DEBUG] Found SQL in tool_input[{key}]: {found}")
                            return found
            elif isinstance(tool_input, str) and 'select' in tool_input.lower():
                found = SmartVisualizer._find_sql_in_text(tool_input)
                if found:
                    print(f"[DEBUG] Found SQL in tool_input string: {found}")
                    return found
                
            # Check action log for embedded SQL
            log_txt = step.get('log')
            if isinstance(log_txt, str):
                found = SmartVisualizer._find_sql_in_text(log_txt)
                if found:
                    print(f"[DEBUG] Found SQL in log: {found}")
                    return found
                
            # Check observation for echoed SQL (e.g., from query_checker)
            observation = step.get('observation', '')
            if isinstance(observation, str):
                found = SmartVisualizer._find_sql_in_text(observation)
                if found:
                    print(f"[DEBUG] Found SQL in observation: {found}")
                    return found
                
        print("[DEBUG] No SQL found in any step")
        return None

    @staticmethod
    def _find_sql_in_text(text: str) -> Optional[str]:
        """Find a SQL SELECT statement inside arbitrary text and normalize it."""
        if not text:
            return None
        # Remove code fences
        cleaned = re.sub(r"```(?:sql)?|```", "", text, flags=re.IGNORECASE)
        # Try to capture from SELECT ... (until ; or end)
        match = re.search(r"select\s+[\s\S]+?(?:;|$)", cleaned, flags=re.IGNORECASE)
        if match:
            sql = match.group(0).strip()
            # Normalize whitespace
            sql = re.sub(r"\s+", " ", sql)
            # Remove trailing semicolon
            if sql.endswith(';'):
                sql = sql[:-1]
            return sql
        return None

    @staticmethod
    def analyze_question_intent(question: str) -> Dict[str, Any]:
        """Analyze user question to understand visualization intent."""
        question_lower = question.lower()
        
        intent = {
            'chart_type': 'bar',  # default
            'aggregation': None,
            'top_n': None,
            'direction': 'top',
            'x_keywords': [],
            'y_keywords': [],
            'categorical_hints': [],
            'temporal_hints': []
        }
        
        # Chart type hints (explicit phrases take precedence)
        explicit_pie_terms = ['pie chart', 'piechart', 'pie', 'donut chart', 'doughnut chart']
        explicit_scatter_terms = ['scatter plot', 'scatterplot', 'scatter', 'bubble chart']
        explicit_line_terms = ['line chart', 'linechart', 'line graph']
        explicit_bar_terms = ['bar chart', 'barchart', 'bar graph']

        if any(term in question_lower for term in explicit_pie_terms):
            intent['chart_type'] = 'pie'
        elif any(term in question_lower for term in explicit_scatter_terms):
            intent['chart_type'] = 'scatter'
        elif any(term in question_lower for term in explicit_line_terms):
            intent['chart_type'] = 'line'
        elif any(term in question_lower for term in explicit_bar_terms):
            intent['chart_type'] = 'bar'
        else:
            # Generic semantic hints (lower priority)
            if any(word in question_lower for word in ['distribution', 'breakdown', 'split', 'share', 'percentage']):
                intent['chart_type'] = 'pie'
            elif any(word in question_lower for word in ['trend', 'over time', 'timeline', 'time series']):
                intent['chart_type'] = 'line'
            elif any(word in question_lower for word in ['correlation', 'relationship', 'vs', 'versus', 'against']):
                intent['chart_type'] = 'scatter'
            elif any(word in question_lower for word in ['compare', 'comparison', 'top', 'bottom', 'ranking']):
                intent['chart_type'] = 'bar'
            
        # Aggregation hints
        if any(word in question_lower for word in ['total', 'sum']):
            intent['aggregation'] = 'sum'
        elif any(word in question_lower for word in ['count', 'number of']):
            intent['aggregation'] = 'count'
        elif any(word in question_lower for word in ['average', 'avg', 'mean']):
            intent['aggregation'] = 'avg'
            
        # Top-N detection
        top_patterns = [
            r'top\s+(\d+)', r'first\s+(\d+)', r'highest\s+(\d+)', 
            r'largest\s+(\d+)', r'most\s+(\d+)', r'biggest\s+(\d+)'
        ]
        bottom_patterns = [
            r'bottom\s+(\d+)', r'last\s+(\d+)', r'lowest\s+(\d+)',
            r'smallest\s+(\d+)', r'least\s+(\d+)', r'worst\s+(\d+)'
        ]
        
        for pattern in top_patterns:
            match = re.search(pattern, question_lower)
            if match:
                intent['top_n'] = int(match.group(1))
                intent['direction'] = 'top'
                break
                
        for pattern in bottom_patterns:
            match = re.search(pattern, question_lower)
            if match:
                intent['top_n'] = int(match.group(1))
                intent['direction'] = 'bottom'
                break
                
        # Extract potential column keywords
        words = re.findall(r'\b\w+\b', question_lower)
        intent['x_keywords'] = [w for w in words if w in ['branch', 'department', 'college', 'category', 'type', 'name']]
        intent['y_keywords'] = [w for w in words if w in ['seats', 'count', 'total', 'amount', 'score', 'value']]
        
        return intent

    @staticmethod
    def smart_column_selection(df: pd.DataFrame, question: str, sql: str = None) -> Dict[str, str]:
        """Intelligently select x and y columns based on data analysis and question intent."""
        if df.empty:
            return {'x_col': None, 'y_col': None}
            
        intent = SmartVisualizer.analyze_question_intent(question)
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        x_col = None
        y_col = None
        
        # 1. Try to parse SQL for explicit column selection
        if sql:
            parsed = SmartVisualizer.parse_sql_columns(sql)
            if parsed['x_col'] and parsed['x_col'] in df.columns:
                x_col = parsed['x_col']
            if parsed['y_col'] and parsed['y_col'] in df.columns:
                y_col = parsed['y_col']
        
        # 2. Smart column selection based on data characteristics
        if not x_col:
            # Look for categorical columns that match question keywords
            for col in categorical_cols:
                col_lower = col.lower()
                if any(keyword in col_lower for keyword in intent['x_keywords']):
                    x_col = col
                    break
            
            # Fallback: use first categorical column or detect ID-like numerics
            if not x_col:
                if categorical_cols:
                    x_col = categorical_cols[0]
                else:
                    # Check for ID-like numeric columns (high cardinality, low values)
                    for col in numeric_cols:
                        if SmartVisualizer.is_identifier_column(df[col], col):
                            x_col = col
                            break
        
        if not y_col:
            # Look for numeric columns that match question keywords
            for col in numeric_cols:
                col_lower = col.lower()
                if any(keyword in col_lower for keyword in intent['y_keywords']):
                    y_col = col
                    break
            
            # Fallback: use first numeric column that's not the x_col
            if not y_col:
                for col in numeric_cols:
                    if col != x_col:
                        y_col = col
                        break
        
        # 3. Handle aggregation intent hints (do not override existing aliases)
        if intent['aggregation'] and len(df) > 1 and x_col:
            if intent['aggregation'] == 'sum' and y_col:
                # Data might need aggregation later; keep detected y_col
                pass
            elif intent['aggregation'] == 'count':
                # If SQL already provided an alias like student_count, keep it.
                # Only set placeholder if y_col is still None.
                if not y_col:
                    # Try to find an existing count-like column first
                    for col in df.columns:
                        if isinstance(col, str) and re.search(r"count|total", col, re.IGNORECASE):
                            y_col = col
                            break
                    if not y_col:
                        y_col = 'count'  # Will be created in preparation if needed
        
        return {'x_col': x_col, 'y_col': y_col, 'intent': intent}

    @staticmethod
    def is_identifier_column(series: pd.Series, col_name: str) -> bool:
        """Detect if a numeric column is actually an identifier."""
        col_lower = col_name.lower()
        
        # Name-based detection
        if any(pattern in col_lower for pattern in ['code', 'id', 'number', 'roll']):
            return True
            
        # Statistical detection
        if series.dtype in ['int64', 'float64']:
            unique_ratio = series.nunique() / len(series)
            # High cardinality suggests identifier
            if unique_ratio > 0.8 and series.nunique() > 10:
                return True
                
        return False

    @staticmethod
    def parse_sql_columns(sql: str) -> Dict[str, Optional[str]]:
        """Parse SQL to extract likely x and y columns."""
        if not sql:
            return {'x_col': None, 'y_col': None}
            
        # Extract SELECT clause
        select_match = re.search(r'select\s+(.*?)\s+from', sql, re.IGNORECASE | re.DOTALL)
        if not select_match:
            return {'x_col': None, 'y_col': None}
            
        select_clause = select_match.group(1)
        columns = [col.strip() for col in select_clause.split(',')]
        
        x_col = None
        y_col = None
        
        for col in columns:
            # Remove table prefixes and clean
            clean_col = re.sub(r'.*\.', '', col)
            clean_col = re.sub(r'\s+as\s+.*', '', clean_col, flags=re.IGNORECASE)
            clean_col = clean_col.strip('"[]')
            
            # Check for aggregation functions (likely y-axis)
            if re.search(r'(sum|count|avg|min|max)\s*\(', col, re.IGNORECASE):
                if not y_col:
                    # Extract alias if present
                    alias_match = re.search(r'\s+as\s+(["\w\[\]]+)', col, re.IGNORECASE)
                    y_col = alias_match.group(1).strip('"[]') if alias_match else clean_col
            else:
                if not x_col:
                    x_col = clean_col
                    
        return {'x_col': x_col, 'y_col': y_col}

    @staticmethod
    def prepare_data_for_visualization(df: pd.DataFrame, selection: Dict[str, Any]) -> pd.DataFrame:
        """Prepare and aggregate data based on column selection and intent."""
        if df.empty:
            return df
            
        x_col = selection.get('x_col')
        y_col = selection.get('y_col')
        intent = selection.get('intent', {})
        original_cols = df.columns.tolist()

        
        # Handle missing y_col with count aggregation
        if x_col and intent.get('aggregation') == 'count':
            # If explicit count-like column exists, use it
            if not y_col or y_col not in df.columns:
                count_like = None
                for col in df.columns:
                    if isinstance(col, str) and re.search(r"count|total", col, re.IGNORECASE):
                        count_like = col
                        break
                if count_like:
                    selection['y_col'] = count_like
                    y_col = count_like
                else:
                    # Create count aggregation from rows per category
                    result_df = df.groupby(x_col).size().reset_index(name='count')
                    selection['y_col'] = 'count'
                    return result_df
            
        # Handle multiple numeric columns that need aggregation (like OC, BC, etc.)
        if x_col and not y_col:
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if len(numeric_cols) > 1:
                # Sum all numeric columns to create a total
                total_col = 'total'
                df[total_col] = df[numeric_cols].sum(axis=1)
                selection['y_col'] = total_col
                
        # If x_col is missing, try to synthesize a sensible x/y
        if not x_col:
            # Case: single-row, single-metric result (e.g., SELECT COUNT(*))
            if df.shape[0] == 1:
                # Prefer an explicit numeric column
                num_cols = df.select_dtypes(include=['number']).columns.tolist()
                chosen_y = None
                if y_col and y_col in df.columns:
                    chosen_y = y_col
                elif num_cols:
                    chosen_y = num_cols[0]
                else:
                    # If no numeric columns, try to coerce first column
                    chosen_y = df.columns[0]
                    try:
                        df[chosen_y] = pd.to_numeric(df[chosen_y])
                    except Exception:
                        pass
                # Create synthetic categorical axis with a readable label
                metric_label = chosen_y if isinstance(chosen_y, str) else 'value'
                synth = pd.DataFrame({
                    'metric': [metric_label],
                    'value': [df.iloc[0][chosen_y]]
                })
                selection['x_col'] = 'metric'
                selection['y_col'] = 'value'
                return synth
            
            # Case: two columns with one numeric and one categorical → infer x/y
            if df.shape[1] == 2:
                num_cols = df.select_dtypes(include=['number']).columns.tolist()
                cat_cols = [c for c in df.columns if c not in num_cols]
                if len(num_cols) == 1 and len(cat_cols) == 1:
                    selection['x_col'] = cat_cols[0]
                    selection['y_col'] = num_cols[0]
                    x_col = selection['x_col']
                    y_col = selection['y_col']

        # Apply top-N filtering if requested
        if intent.get('top_n') and x_col and selection.get('y_col'):
            y_col = selection['y_col']
            if y_col in df.columns:
                n = intent['top_n']
                if intent.get('direction') == 'top':
                    df = df.nlargest(n, y_col)
                else:
                    df = df.nsmallest(n, y_col)
                    
        # Cast identifier columns to string for categorical plotting
        if x_col and x_col in df.columns:
            if SmartVisualizer.is_identifier_column(df[x_col], x_col):
                df[x_col] = df[x_col].astype(str)
                
        return df

    @staticmethod
    def create_smart_visualization_with_title(df: pd.DataFrame, selection: Dict[str, Any], title: str) -> Optional[go.Figure]:
        """Create visualization with custom title."""
        return SmartVisualizer._create_visualization(df, selection, title)
    
    @staticmethod
    def create_smart_visualization(df: pd.DataFrame, selection: Dict[str, Any], question: str) -> Optional[go.Figure]:
        """Create an intelligent Plotly visualization."""
        if df.empty:
            return None
            
        x_col = selection.get('x_col')
        y_col = selection.get('y_col')
        intent = selection.get('intent', {})
        chart_type = intent.get('chart_type', 'bar')
        
        # Handle indicator-style chart if we synthesized a single value
        if x_col == 'metric' and y_col == 'value' and set(df.columns) >= {'metric', 'value'}:
            try:
                fig = go.Figure(go.Indicator(
                    mode="number",
                    value=float(df['value'].iloc[0]),
                    title={"text": str(df['metric'].iloc[0])}
                ))
                fig.update_layout(height=300)
                return fig
            except Exception:
                pass

        if not x_col or not y_col or x_col not in df.columns or y_col not in df.columns:
            return None
            
        title = f"{chart_type.title()} Chart: {question[:60]}..."
        return SmartVisualizer._create_visualization(df, selection, title)
    
    @staticmethod
    def _create_visualization(df: pd.DataFrame, selection: Dict[str, Any], title: str) -> Optional[go.Figure]:
        """Internal method to create visualization with given title."""
        if df.empty:
            return None
            
        x_col = selection.get('x_col')
        y_col = selection.get('y_col')
        intent = selection.get('intent', {})
        chart_type = intent.get('chart_type', 'bar')
        
        # Handle indicator-style chart if we synthesized a single value
        if x_col == 'metric' and y_col == 'value' and set(df.columns) >= {'metric', 'value'}:
            try:
                fig = go.Figure(go.Indicator(
                    mode="number",
                    value=float(df['value'].iloc[0]),
                    title={"text": str(df['metric'].iloc[0])}
                ))
                fig.update_layout(height=300)
                return fig
            except Exception:
                pass

        if not x_col or not y_col or x_col not in df.columns or y_col not in df.columns:
            return None
        
        try:
            fig = None
            
            if chart_type == 'bar':
                fig = px.bar(df, x=x_col, y=y_col, title=title)
                
            elif chart_type == 'pie':
                fig = px.pie(df, names=x_col, values=y_col, title=title)
                
            elif chart_type == 'line':
                fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
                
            elif chart_type == 'scatter':
                fig = px.scatter(df, x=x_col, y=y_col, title=title)
                
            if fig:
                # Apply smart styling
                fig.update_layout(
                    title_font_size=16,
                    xaxis_title_font_size=12,
                    yaxis_title_font_size=12,
                    height=500,
                    showlegend=chart_type in ['pie', 'scatter']
                )
                
                # Rotate x-axis labels if needed
                if chart_type == 'bar' and len(df) > 8:
                    fig.update_xaxes(tickangle=45)
                    
            return fig
            
        except Exception as e:
            print(f"Error creating visualization: {e}")
            return None

    @staticmethod
    def visualize_from_trace(question: str, trace: Dict[str, Any]) -> Tuple[Optional[go.Figure], Optional[pd.DataFrame], Optional[str]]:
        """
        Main method to create visualization from question and agent trace.
        Returns a tuple of (Plotly Figure, DataFrame, SQL Query).
        """
        engine = SmartVisualizer.get_database_engine()
        if not engine:
            print("No database available for visualization")
            return None, None, None

        # Check for LLM-provided visualization metadata first
        viz_metadata = trace.get('viz_metadata')
        if viz_metadata:
            print(f"Using LLM-provided visualization metadata: {viz_metadata}")

        # Prefer final_sql if already extracted by chatbot
        sql = trace.get('final_sql')

        # Fallback to extracting from full trace if needed
        if not sql:
            sql = SmartVisualizer.extract_sql_from_trace(trace)
        
        if not sql:
            print("No SQL found in trace")
            return None, None, None

        print(f"Using SQL from trace: {sql}")

        # Execute SQL (prefer full data: strip LIMIT/TOP if present)
        sql_no_limit = sql
        try:
            sql_no_limit = re.sub(r"\s+limit\s+\d+\s*$", "", sql, flags=re.IGNORECASE)
            sql_no_limit = re.sub(r"\s+fetch\s+first\s+\d+\s+rows\s+only\s*$", "", sql_no_limit, flags=re.IGNORECASE)
            sql_no_limit = re.sub(r"\s+top\s+\d+\s+", " ", sql_no_limit, flags=re.IGNORECASE)
            df = pd.read_sql_query(sql_no_limit, engine)
            print(f"Retrieved {len(df)} rows from database")
        except Exception as e:
            print(f"Error executing SQL: {e}")
            return None, None, sql_no_limit  # Return SQL even on failure

        if df.empty:
            print("No data returned from query")
            return None, df, sql_no_limit

        # Use LLM metadata if available, otherwise fall back to smart selection
        if viz_metadata and 'x_column' in viz_metadata and 'y_column' in viz_metadata:
            x_col = viz_metadata['x_column']
            y_col = viz_metadata['y_column']
            chart_type = viz_metadata.get('chart_type', 'bar')
            title = viz_metadata.get('title', f"{chart_type.title()} Chart: {question[:60]}...")
            
            # Validate columns exist in dataframe
            if x_col in df.columns and y_col in df.columns:
                selection = {
                    'x_col': x_col,
                    'y_col': y_col,
                    'intent': {'chart_type': chart_type}
                }
                print(f"Using LLM-specified columns: x={x_col}, y={y_col}, chart_type={chart_type}")
            else:
                print(f"LLM-specified columns not found in data. Available: {list(df.columns)}")
                print("Falling back to smart column selection")
                selection = SmartVisualizer.smart_column_selection(df, question, sql)
        else:
            # Fallback to smart column selection
            selection = SmartVisualizer.smart_column_selection(df, question, sql)
            print(f"Selected columns: x={selection.get('x_col')}, y={selection.get('y_col')}")

        # Prepare data for visualization, but keep original df for table view
        prepared_df = SmartVisualizer.prepare_data_for_visualization(df.copy(), selection)

        # Create visualization with custom title if provided by LLM
        if viz_metadata and 'title' in viz_metadata:
            fig = SmartVisualizer.create_smart_visualization_with_title(prepared_df, selection, viz_metadata['title'])
        else:
            fig = SmartVisualizer.create_smart_visualization(prepared_df, selection, question)

        return fig, df, sql_no_limit
