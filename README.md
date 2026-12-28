# Text-to-SQL Generator

An AI-powered application that converts natural language questions into SQL queries and executes them on a SQLite database. It uses LangChain and the Groq API to analyze questions and generate SQL queries, with validation and read-only execution for safer database access.

## Features

- Converts natural language questions into SQL queries.
- Uses Groq API with the OpenAI GPT-OSS 120B model for SQL generation.
- Automatically retrieves the SQLite database schema.
- Analyzes query intent, required tables, and columns.
- Uses LangChain `RunnableParallel` for parallel analysis.
- Uses `RunnableBranch` for conditional workflow routing.
- Handles valid, ambiguous, and unsupported questions.
- Validates generated SQL queries before execution.
- Allows only SELECT queries on approved database tables.
- Rejects destructive SQL operations and multiple SQL statements.
- Executes queries using SQLite in read-only mode.
- Implements query caching with a 5-minute time-to-live (TTL).
- Provides an interactive Streamlit interface.
- Includes evaluation tests for workflow behavior and SQL guardrails.

## Technologies Used

- Python
- LangChain
- LangChain Core
- LangChain-Groq
- Groq API
- OpenAI GPT-OSS 120B
- SQLite
- Streamlit
- SQLGlot
- Pandas
- Python-dotenv

## Project Structure

```text
text-to-sql-generator/
|
|-- database/
|   |-- database.py
|   |-- sample.db
|
|-- utils/
|   |-- schema.py
|   |-- sql_validator.py
|
|-- evals/
|   |-- evaluate_workflow.py
|
|-- app.py
|-- test_database.py
|-- test_groq.py
|-- test_groq_generation.py
|-- test_invalid_sql.py
|-- test_sql_execution.py
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sameena-2004/text-to-sql-generator.git
cd text-to-sql-generator
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Groq API key

Create a `.env` file in the project root directory and add:

```text
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your actual Groq API key.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Example

**Input:**

```text
Show all customers from Hyderabad
```

**Generated SQL:**

```sql
SELECT * FROM customers
WHERE city = 'Hyderabad';
```

**Output:**

The application executes the generated query and displays the matching customer records in a table.

## Workflow

1. Accept a natural language question from the user.
2. Retrieve the database schema.
3. Classify the question as valid, ambiguous, or unsupported.
4. Analyze query intent, required tables, and columns in parallel.
5. Generate the SQL query using the Groq LLM.
6. Validate the generated SQL query.
7. Execute valid queries against SQLite in read-only mode.
8. Display the generated SQL, validation status, execution status, and query results.

## SQL Safety and Guardrails

- Only SELECT queries are permitted.
- Only approved database tables (`customers` and `orders`) can be accessed.
- Multiple SQL statements are rejected.
- Destructive SQL operations such as DROP, DELETE, UPDATE, and INSERT are not permitted.
- Database-qualified table references and SELECT INTO operations are rejected.
- Queries are validated using SQLGlot before execution.
- SQLite connections use read-only mode.

These safeguards reduce the risk of unintended database modifications. They do not guarantee protection against every possible SQL or application-level attack.

## Query Caching

The application implements caching to reduce repeated processing:

- SQL generation results are cached using Streamlit's caching mechanism.
- Successful SQL execution results are cached in memory.
- Both caches use a 5-minute TTL.
- Failed SQL executions are not cached.

The execution cache is in-memory and resets when the application process restarts.

## Evaluation

The project includes an evaluation script to test workflow behavior and SQL guardrails.

Run:

```bash
python evals/evaluate_workflow.py
```

The evaluation covers:

- Valid natural language questions.
- Ambiguous questions.
- Unsupported questions.
- Unauthorized table access.
- Destructive SQL queries.
- Multiple SQL statements.

Workflow evaluation requires access to the Groq API. Tests affected by API rate limits are reported as skipped.

## Future Improvements

- Support additional database systems.
- Improve SQL generation accuracy.
- Add query history and downloadable results.
- Expand evaluation datasets and test coverage.
- Improve error handling and user experience.
