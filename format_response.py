def format_backend_response(backend_data):
    """
    Convert backend response to the specified structure:
    {
        response: <the humane response>,
        metadata: [about tables]
    }
    """
    
    # Extract the human response from the reply
    response = backend_data.get('reply', '')
    
    # Extract metadata from trace
    metadata = []
    trace = backend_data.get('trace', {})
    intermediate_steps = trace.get('intermediate_steps', [])
    
    # Process intermediate steps to extract table information
    table_info = {}
    
    for step in intermediate_steps:
        tool = step.get('tool', '')
        tool_input = step.get('tool_input', {})
        observation = step.get('observation', '')
        
        if tool == 'sql_db_list_tables':
            table_info['available_tables'] = observation.split(', ') if observation else []
        elif tool == 'sql_db_schema':
            table_names = tool_input.get('table_names', '')
            if table_names and observation:
                # Parse table schema
                table_info['table_schemas'] = {table_names: observation}
        elif tool == 'sql_db_query':
            # Extract query results info
            if observation:
                results_count = len(observation) if isinstance(observation, list) else 0
                table_info['query_results_count'] = results_count
    
    # Add final SQL and row count from trace
    if trace.get('final_sql'):
        table_info['final_sql'] = trace['final_sql']
    
    if trace.get('row_count'):
        table_info['total_rows'] = trace['row_count']
    
    # Add visualization metadata if available
    viz_metadata = trace.get('viz_metadata', {})
    if viz_metadata:
        table_info['visualization'] = viz_metadata
    
    # Convert table_info to metadata array
    if table_info:
        metadata.append(table_info)
    
    return {
        'response': response,
        'metadata': metadata
    }

# Example usage with your provided data
if __name__ == "__main__":
    backend_data = {
        "reply": "**Members who survived the Titanic**\n\n| PassengerId | Name |\n|-------------|------|\n| 2 | Cumings, Mrs. John Bradley (Florence Briggs Thayer) |\n| 3 | Heikkinen, Miss. Laina |\n| 4 | Futrelle, Mrs. Jacques Heath (Lily May Peel) |\n| 9 | Johnson, Mrs. Oscar W (Elisabeth Vilhelmina Berg) |\n| 10 | Nasser, Mrs. Nicholas (Adele Achem) |\n| 11 | Sandstrom, Miss. Marguerite Rut |\n| 12 | Bonnell, Miss. Elizabeth |\n| 16 | Hewlett, Mrs. (Mary D Kingcome) |\n| 18 | Williams, Mr. Charles Eugene |\n| 20 | Masselmani, Mrs. Fatima |\n\n**Visualization metadata**\n\n```json\n\n```\n\nNote: Showing first 10 rows out of 342. See 'Visualization & Data → Full Results' for the complete list.",
        "history": [
            [
                "list all memebers who survied titanic",
                "**Members who survived the Titanic**\n\n| PassengerId | Name |\n|-------------|------|\n| 2 | Cumings, Mrs. John Bradley (Florence Briggs Thayer) |\n| 3 | Heikkinen, Miss. Laina |\n| 4 | Futrelle, Mrs. Jacques Heath (Lily May Peel) |\n| 9 | Johnson, Mrs. Oscar W (Elisabeth Vilhelmina Berg) |\n| 10 | Nasser, Mrs. Nicholas (Adele Achem) |\n| 11 | Sandstrom, Miss. Marguerite Rut |\n| 12 | Bonnell, Miss. Elizabeth |\n| 16 | Hewlett, Mrs. (Mary D Kingcome) |\n| 18 | Williams, Mr. Charles Eugene |\n| 20 | Masselmani, Mrs. Fatima |\n\n**Visualization metadata**\n\n```json\n\n```\n\nNote: Showing first 10 rows out of 342. See 'Visualization & Data → Full Results' for the complete list."
            ]
        ],
        "trace": {
            "intermediate_steps": [
                {
                    "tool": "sql_db_list_tables",
                    "tool_input": {},
                    "log": "\nInvoking: `sql_db_list_tables` with `{}`\n\n\n",
                    "observation": "branch_code_with_branch_names, iris, list_of_college_names_with_codes, seats_remaining_after_round1_allotment, seats_remaining_after_round2_allotment, seats_remaining_after_round3_allotment, student_allotment_to_colleges_in_round1, student_allotment_to_colleges_in_round2, student_allotment_to_colleges_in_round3, student_results_2024, titanic"
                },
                {
                    "tool": "sql_db_schema",
                    "tool_input": {
                        "table_names": "titanic"
                    },
                    "log": "\nInvoking: `sql_db_schema` with `{'table_names': 'titanic'}`\n\n\n",
                    "observation": "\nCREATE TABLE titanic (\n\t\"PassengerId\" BIGINT, \n\t\"Survived\" BIGINT, \n\t\"Pclass\" BIGINT, \n\t\"Name\" TEXT, \n\t\"Sex\" TEXT, \n\t\"Age\" FLOAT, \n\t\"SibSp\" BIGINT, \n\t\"Parch\" BIGINT, \n\t\"Ticket\" TEXT, \n\t\"Fare\" FLOAT, \n\t\"Cabin\" TEXT, \n\t\"Embarked\" TEXT\n)\n\n/*\n3 rows from titanic table:\nPassengerId\tSurvived\tPclass\tName\tSex\tAge\tSibSp\tParch\tTicket\tFare\tCabin\tEmbarked\n1\t0\t3\tBraund, Mr. Owen Harris\tmale\t22.0\t1\t0\tA/5 21171\t7.25\tNone\tS\n2\t1\t1\tCumings, Mrs. John Bradley (Florence Briggs Thayer)\tfemale\t38.0\t1\t0\tPC 17599\t71.2833\tC85\tC\n3\t1\t3\tHeikkinen, Miss. Laina\tfemale\t26.0\t0\t0\tSTON/O2. 3101282\t7.925\tNone\tS\n*/"
                },
                {
                    "tool": "sql_db_query_checker",
                    "tool_input": {
                        "query": "SELECT PassengerId, Name FROM titanic WHERE Survived = 1 LIMIT 10;"
                    },
                    "log": "\nInvoking: `sql_db_query_checker` with `{'query': 'SELECT PassengerId, Name FROM titanic WHERE Survived = 1 LIMIT 10;'}`\n\n\n",
                    "observation": "SELECT PassengerId, Name FROM titanic WHERE Survived = 1 LIMIT 10;"
                },
                {
                    "tool": "sql_db_query",
                    "tool_input": {
                        "query": "SELECT PassengerId, Name FROM titanic WHERE Survived = 1 LIMIT 10;"
                    },
                    "log": "\nInvoking: `sql_db_query` with `{'query': 'SELECT PassengerId, Name FROM titanic WHERE Survived = 1 LIMIT 10;'}`\n\n\n",
                    "observation": "[(2, 'Cumings, Mrs. John Bradley (Florence Briggs Thayer)'), (3, 'Heikkinen, Miss. Laina'), (4, 'Futrelle, Mrs. Jacques Heath (Lily May Peel)'), (9, 'Johnson, Mrs. Oscar W (Elisabeth Vilhelmina Berg)'), (10, 'Nasser, Mrs. Nicholas (Adele Achem)'), (11, 'Sandstrom, Miss. Marguerite Rut'), (12, 'Bonnell, Miss. Elizabeth'), (16, 'Hewlett, Mrs. (Mary D Kingcome) '), (18, 'Williams, Mr. Charles Eugene'), (20, 'Masselmani, Mrs. Fatima')]"
                }
            ],
            "viz_metadata": {
                "chart_type": "bar",
                "x_column": "Name",
                "y_column": "PassengerId",
                "title": "Surviving Titanic Passengers (First 10)"
            },
            "final_sql": "SELECT PassengerId, Name FROM titanic WHERE Survived = 1 LIMIT 10",
            "row_count": 342
        }
    }
    
    formatted = format_backend_response(backend_data)
    import json
    print(json.dumps(formatted, indent=2))
