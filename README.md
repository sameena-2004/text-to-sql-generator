
# Text-to-SQL Generator

An AI-powered application that converts natural language questions into SQL queries and executes them on a SQLite database.

## Features

- Converts natural language questions into SQL queries.
- Uses Groq API for AI-powered SQL generation.
- Automatically retrieves database schema.
- Analyzes query intent, tables, and columns.
- Uses parallel processing and conditional routing in the LangChain workflow.
- Validates SQL queries before execution.
- Allows only SELECT queries on permitted tables.
- Executes queries using SQLite in read-only mode.
- Displays query results through a Streamlit interface.

## Technologies Used

- Python
- LangChain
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
│
├── database/
│   ├── database.py
│   └── sample.db
│
├── utils/
│   ├── schema.py
│   └── sql_validator.py
│
├── app.py
├── test_database.py
├── test_groq.py
├── test_groq_generation.py
├── test_invalid_sql.py
├── test_sql_execution.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd text-to-sql-generator
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Groq API Key

Create a `.env` file in the project root directory.

Add:

```text
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your own API key.

### 6. Run the application

```bash
streamlit run app.py
```

## Example

**Input:**

Show all customers from Hyderabad

**Generated SQL:**

```sql
SELECT * FROM customers WHERE city = 'Hyderabad';
```

**Output:**

The application displays matching customer records in a table.

## SQL Safety

- Only SELECT queries are permitted.
- Only approved database tables can be accessed.
- SQL queries are validated before execution.
- SQLite is opened in read-only mode.

These checks provide basic safeguards for SQL execution.

## Future Improvements

- Support more database systems.
- Improve SQL generation accuracy.
- Add query history.
- Improve error handling and user experience.
