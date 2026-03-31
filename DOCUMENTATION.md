# Mortgage Risk Assessment Agentic AI - Complete Documentation

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [System Components](#system-components)
4. [Installation & Setup](#installation--setup)
5. [Database Schema](#database-schema)
6. [API Documentation](#api-documentation)
7. [LangGraph Workflow](#langgraph-workflow)
8. [MCP Server](#mcp-server)
9. [Security & Guardrails](#security--guardrails)
10. [Development Guide](#development-guide)
11. [Testing & Examples](#testing--examples)
12. [Deployment](#deployment)
13. [Troubleshooting](#troubleshooting)

---

## Project Overview

The **Mortgage Risk Assessment Agentic AI** is a sophisticated proof-of-concept application that demonstrates natural language to SQL conversion for mortgage risk analytics. The system uses a multi-agent architecture powered by LangGraph to provide intelligent, conversational access to mortgage risk data.

### Key Features

- **Natural Language Interface**: Users can ask questions in plain English about mortgage risk data
- **Multi-Agent Workflow**: Intelligent routing between analytics, explanation, and data issue handling
- **SQL Generation & Validation**: Automatic generation of safe SELECT queries with comprehensive validation
- **Enterprise-Grade Persistence**: PostgreSQL-based conversation history and checkpoint management
- **Real-time Analytics**: Instant access to loan, borrower, performance, and risk score data
- **Security-First Design**: Multiple layers of SQL injection protection and access controls

### Technology Stack

- **Backend**: FastAPI, Python 3.10+
- **AI/ML**: LangChain, LangGraph, OpenAI GPT-4o-mini
- **Database**: PostgreSQL with psycopg2
- **UI**: Streamlit
- **Tool Protocol**: Custom MCP (Model Context Protocol) implementation
- **Persistence**: LangGraph PostgreSQL Checkpoints

---

## Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit UI  │───▶│   FastAPI       │───▶│   LangGraph     │
│   (Port 8501)   │    │   Backend       │    │   Workflow      │
│                 │    │   (Port 8000)   │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
                                                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │◀───│   MCP Server    │◀───│   Agent Tools   │
│   Database      │    │   (Port 9000)   │    │                 │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Component Interactions

1. **User Interface**: Streamlit provides an intuitive chat interface
2. **API Gateway**: FastAPI handles HTTP requests and session management
3. **Workflow Engine**: LangGraph orchestrates multi-agent processing
4. **Tool Server**: MCP server provides secure database access
5. **Data Layer**: PostgreSQL stores both application data and conversation history

---

## System Components

### 1. FastAPI Backend (`src/api/fastapi_app.py`)

The main API server that handles chat requests and orchestrates the LangGraph workflow.

**Key Features:**
- Session management with UUID generation
- Multi-user support with thread-based isolation
- PostgreSQL checkpoint integration for conversation persistence
- Error handling and graceful degradation

**Endpoints:**
- `POST /chat`: Main chat endpoint with session management
- Auto-generated Swagger documentation at `/docs`

### 2. LangGraph Workflow (`src/graph/`)

The core AI workflow engine that processes user requests through multiple specialized agents.

**Components:**
- `workflow.py`: Workflow definition and graph compilation
- `nodes.py`: Individual agent implementations
- `state.py`: Typed state management for conversation flow

**Agent Types:**
- **Router**: Classifies requests into analytics/explain/data_issue categories
- **Analytics Agent**: Handles SQL generation and execution
- **Explain Agent**: Provides conceptual explanations
- **Data Issue Agent**: Helps debug data quality problems

### 3. MCP Server (`mcp_server/server.py`)

Model Context Protocol server providing secure database access tools.

**Endpoints:**
- `POST /schema_lookup`: Returns database schema information
- `POST /query_postgres_select`: Executes validated SELECT queries
- `GET /health`: Health check endpoint

**Security Features:**
- SQL injection protection through regex validation
- SELECT-only query enforcement
- Table access whitelisting
- Single statement enforcement

### 4. Streamlit UI (`src/ui/streamlit_app.py`)

User-friendly chat interface for interacting with the system.

**Features:**
- Real-time chat interface
- Session persistence across interactions
- Message history display
- Error handling and user feedback

### 5. Tool Integration (`src/tools/`)

LangChain tools that bridge the workflow with the MCP server.

**Components:**
- `langgraph_tools.py`: LangChain tool definitions
- `mcp_client.py`: HTTP client for MCP server communication
- `sql_guardrails.py`: Additional SQL validation layer

---

## Installation & Setup

### Prerequisites

- Python 3.10 or higher
- PostgreSQL 12 or higher
- Git

### Step 1: Clone and Setup Environment

```bash
git clone <repository-url>
cd MortgageRiskAssessment_AgenticAI
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Step 2: Configure Environment

Create a `.env` file in the project root:

```env
# Database Configuration
PG_HOST=localhost
PG_PORT=5432
PG_DB=postgres
PG_USER=postgres
PG_PASSWORD=your_password

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key

# MCP Server Configuration
MCP_BASE_URL=http://127.0.0.1:9000
```

### Step 3: Database Setup

Execute the database schema setup:

```sql
-- Create main application tables
-- (Run the provided SQL scripts in your PostgreSQL instance)

-- Tables needed:
-- - loan
-- - borrower  
-- - loan_performance
-- - risk_scores
```

### Step 4: Start the Services

You need 3 terminals running simultaneously:

**Terminal 1: MCP Server**
```bash
.venv\Scripts\activate
python -m uvicorn mcp_server.server:app --host 127.0.0.1 --port 9000 --reload
```

**Terminal 2: FastAPI Backend**
```bash
.venv\Scripts\activate
uvicorn src.api.fastapi_app:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 3: Streamlit UI**
```bash
.venv\Scripts\activate
streamlit run src/ui/streamlit_app.py
```

### Step 5: Verify Installation

1. **MCP Server**: Visit `http://127.0.0.1:9000/docs`
2. **FastAPI Backend**: Visit `http://127.0.0.1:8000/docs`
3. **Streamlit UI**: Open the automatically launched browser tab

---

## Database Schema

### Core Tables

#### `loan`
Stores loan information and basic details.

#### `borrower`
Contains borrower demographic and credit information.

#### `loan_performance`
Tracks loan performance metrics and payment history.

#### `risk_scores`
Stores risk assessment scores and ratings.

### LangGraph Checkpoint Tables

The system automatically creates PostgreSQL tables for conversation persistence:

- `checkpoints`: Stores conversation state and workflow checkpoints
- `checkpoint_writes`: Tracks state changes over time

### Schema Access

The schema can be queried through the MCP server:

```bash
curl -X POST http://127.0.0.1:9000/schema_lookup
```

---

## API Documentation

### FastAPI Backend

#### POST /chat

**Description**: Main chat endpoint for processing user queries

**Request Body**:
```json
{
  "session_id": "optional-session-identifier",
  "user_id": "optional-user-identifier", 
  "message": "Show me high-risk loans from this month"
}
```

**Response**:
```json
{
  "session_id": "generated-or-provided-session-id",
  "answer": "Based on the data, there are 15 high-risk loans..."
}
```

### MCP Server

#### POST /schema_lookup

**Description**: Returns database schema information

**Request Body**: Empty JSON object `{}`
**Response**: Schema structure with table and column details

#### POST /query_postgres_select

**Description**: Executes validated SELECT queries

**Request Body**:
```json
{
  "query": "SELECT COUNT(*) FROM loan WHERE risk_score > 750"
}
```

**Response**:
```json
{
  "ok": true,
  "columns": ["count"],
  "rows": [{"count": 42}]
}
```

---

## LangGraph Workflow

### Workflow Diagram

```
User Input
    │
    ▼
┌─────────────┐
│   Router    │───┐
└─────────────┘   │
    │             │
    ▼             │
┌─────────────┐   │    ┌─────────────┐
│ Explain     │   │    │ Data Issue  │
│ Agent       │   │    │ Agent       │
└─────────────┘   │    └─────────────┘
                  │
                  ▼
        ┌─────────────────┐
        │ Analytics Agent │
        │ (SQL Generation│
        │  & Execution)   │
        └─────────────────┘
                  │
                  ▼
            Final Answer
```

### Agent Details

#### Router Agent
- **Purpose**: Classify user requests into appropriate processing paths
- **Categories**: analytics, explain, data_issue
- **LLM**: GPT-4o-mini with low temperature for consistent classification

#### Analytics Agent
- **Purpose**: Generate and execute SQL queries for data requests
- **Tools**: schema_lookup, query_postgres_select
- **Features**: Automatic SQL generation, validation, execution, and summarization

#### Explain Agent
- **Purpose**: Provide conceptual explanations about mortgage risk concepts
- **Focus**: Educational responses without data access
- **Use Cases**: "What is a risk score?", "Why do loans become delinquent?"

#### Data Issue Agent
- **Purpose**: Help users debug data quality problems
- **Features**: Suggest verification queries, explain common issues
- **Approach**: Diagnostic and problem-solving focused

---

## MCP Server

### Architecture

The MCP (Model Context Protocol) server provides a secure interface between the AI agents and the database. It implements a simplified version of the MCP specification using FastAPI.

### Security Features

1. **SQL Injection Protection**: Multiple layers of validation
2. **Query Type Restriction**: Only SELECT and WITH...SELECT allowed
3. **Statement Limits**: Single statement enforcement
4. **Keyword Blocking**: DDL/DML keywords explicitly blocked
5. **Table Whitelisting**: Access restricted to approved tables

### API Endpoints

#### Health Check
```http
GET /health
```

#### Schema Lookup
```http
POST /schema_lookup
Content-Type: application/json

{}
```

#### Query Execution
```http
POST /query_postgres_select
Content-Type: application/json

{
  "query": "SELECT * FROM loan LIMIT 10"
}
```

### Error Handling

The server provides detailed error messages for:
- Invalid SQL syntax
- Unauthorized operations
- Database connection issues
- Query validation failures

---

## Security & Guardrails

### Multi-Layer Security Architecture

1. **Application Layer**: FastAPI with request validation
2. **Workflow Layer**: LangGraph with state management
3. **Tool Layer**: LangChain tools with input validation
4. **Protocol Layer**: MCP server with SQL guardrails
5. **Database Layer**: PostgreSQL with user permissions

### SQL Guardrails

#### Validation Layers

1. **MCP Server Validation** (`mcp_server/server.py`):
   ```python
   def _is_select_only(sql: str) -> bool:
       # Checks for SELECT/WITH start
       # Blocks multiple statements
       # Regex blocks dangerous keywords
   ```

2. **Tool Layer Validation** (`src/tools/sql_guardrails.py`):
   ```python
   def validate_select_only(sql: str) -> str | None:
       # Additional validation layer
       # Human-readable error messages
       # Defense in depth
   ```

3. **Agent-Level Controls**:
   - System prompts enforcing SELECT-only behavior
   - Temperature settings for consistent SQL generation
   - Tool usage restrictions

### Data Privacy

- No sensitive data logging in production
- Session isolation between users
- Configurable data retention policies
- Audit trail through PostgreSQL checkpoints

---

## Development Guide

### Project Structure

```
MortgageRiskAssessment_AgenticAI/
├── src/
│   ├── api/                    # FastAPI backend
│   │   └── fastapi_app.py
│   ├── graph/                  # LangGraph workflow
│   │   ├── workflow.py
│   │   ├── nodes.py
│   │   └── state.py
│   ├── tools/                  # LangChain tools
│   │   ├── langgraph_tools.py
│   │   ├── mcp_client.py
│   │   └── sql_guardrails.py
│   ├── ui/                     # Streamlit interface
│   │   └── streamlit_app.py
│   └── db/                     # Database configuration
│       ├── checkpoint_config.py
│       └── working_checkpoint_config.py
├── mcp_server/                 # MCP tool server
│   └── server.py
├── config/                     # Configuration files
├── examples/                   # Sample queries and examples
├── BackupFiles/               # Development examples and tests
└── docs/                      # Documentation
```

### Adding New Agents

1. **Create Agent Node** (`src/graph/nodes.py`):
   ```python
   def new_agent_node(state):
       llm = _llm()
       # Agent implementation
       state["final_answer"] = result
       return state
   ```

2. **Update Workflow** (`src/graph/workflow.py`):
   ```python
   g.add_node("new_agent", new_agent_node)
   # Add routing logic
   ```

3. **Add Router Logic**:
   Update the router system prompt to handle new categories

### Extending Tools

1. **Create MCP Endpoint** (`mcp_server/server.py`):
   ```python
   @app.post("/new_tool")
   def new_tool(req: NewToolRequest):
       # Implementation
   ```

2. **Create LangChain Tool** (`src/tools/langgraph_tools.py`):
   ```python
   @tool
   def new_tool(param: str) -> dict:
       result = mcp_new_tool(param)
       return result
   ```

3. **Update Agent Tools**:
   Add the new tool to agent tool lists

### Configuration Management

Configuration is handled through:
- `.env` file for environment variables
- `config/` directory for structured configuration
- Runtime environment variable overrides

---

## Testing & Examples

### Sample Queries

The system handles various types of mortgage risk questions:

#### Analytics Queries
```json
{
  "session_id": "analytics-1",
  "message": "Show me loans where borrower credit score is below 620"
}

{
  "session_id": "analytics-2", 
  "message": "What is the average loan amount by state?"
}

{
  "session_id": "analytics-3",
  "message": "List loans marked as high risk this month"
}
```

#### Explanation Queries
```json
{
  "session_id": "explain-1",
  "message": "What is a risk score and how is it calculated?"
}

{
  "session_id": "explain-2",
  "message": "Why do loans become delinquent?"
}
```

#### Data Issue Queries
```json
{
  "session_id": "data-1",
  "message": "The numbers seem wrong, can you help me debug?"
}

{
  "session_id": "data-2",
  "message": "I'm getting inconsistent results for risk scores"
}
```

### Testing the System

#### Manual Testing

1. **UI Testing**: Use the Streamlit interface for end-to-end testing
2. **API Testing**: Use Swagger UI or curl for direct API testing
3. **MCP Testing**: Test individual MCP endpoints

#### Automated Testing

Example test script:
```python
import requests

def test_chat_endpoint():
    response = requests.post("http://localhost:8000/chat", json={
        "message": "Show me 5 recent loans"
    })
    assert response.status_code == 200
    assert "final_answer" in response.json()
```

### Development Examples

The `BackupFiles/` directory contains various development examples:
- `agentic_vs_hardcoded.py`: Comparison approaches
- `ai_reasoning_example.py`: AI reasoning patterns
- `example_hybrid_approach.py`: Hybrid implementation examples
- `example_mortgage_tools.py`: Tool usage examples

---

## Deployment

### Production Considerations

#### Security
- Use HTTPS for all endpoints
- Implement API key authentication
- Configure firewall rules
- Enable database SSL
- Regular security updates

#### Scaling
- Load balancer for multiple FastAPI instances
- Database connection pooling
- Redis for session caching (optional)
- Monitoring and logging

#### Monitoring
- Application performance monitoring
- Database query performance
- Error tracking and alerting
- Resource utilization metrics

### Docker Deployment

Create a `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "src.api.fastapi_app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Configuration

Production `.env` example:
```env
# Production Database
PG_HOST=your-production-db
PG_PORT=5432
PG_DB=mortgage_risk_prod
PG_USER=mortgage_app
PG_PASSWORD=secure_password

# OpenAI
OPENAI_API_KEY=prod_openai_key

# Security
SECRET_KEY=your_secret_key
ALLOWED_HOSTS=your-domain.com

# Monitoring
LOG_LEVEL=INFO
SENTRY_DSN=your_sentry_dsn
```

---

## Troubleshooting

### Common Issues

#### 1. MCP Server Connection Failed
**Symptoms**: Timeout errors when accessing database tools
**Solutions**:
- Check if MCP server is running on port 9000
- Verify `MCP_BASE_URL` environment variable
- Check network connectivity between services

#### 2. Database Connection Issues
**Symptoms**: SQL execution failures
**Solutions**:
- Verify PostgreSQL is running
- Check database credentials in `.env`
- Ensure database tables exist
- Test connection with `check_db_tables.sql`

#### 3. OpenAI API Errors
**Symptoms**: LLM-related failures
**Solutions**:
- Verify `OPENAI_API_KEY` is valid
- Check API quota and billing
- Test with simple OpenAI API call

#### 4. LangGraph Checkpoint Issues
**Symptoms**: Conversation history not persisting
**Solutions**:
- Check PostgreSQL connection for checkpoint tables
- Verify `working_checkpoint_config.py` settings
- Run `check_db_tables.sql` to verify table creation

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Health Checks

Regular health check endpoints:
- MCP Server: `GET http://localhost:9000/health`
- FastAPI: `GET http://localhost:8000/docs` (auto-generated)
- Database: Run `check_db_tables.sql`

### Performance Optimization

1. **Database Optimization**:
   - Add indexes on frequently queried columns
   - Monitor query performance
   - Optimize JOIN operations

2. **Application Optimization**:
   - Implement response caching
   - Use connection pooling
   - Monitor memory usage

3. **LLM Optimization**:
   - Use appropriate model sizes
   - Implement response caching
   - Monitor token usage

---

## Contributing

### Development Workflow

1. Fork the repository
2. Create a feature branch
3. Make changes with appropriate tests
4. Update documentation
5. Submit a pull request

### Code Standards

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Add docstrings for all functions
- Include error handling
- Write unit tests for new features

### Documentation Updates

- Update this `DOCUMENTATION.md` for major changes
- Add inline code comments for complex logic
- Update API documentation for endpoint changes
- Maintain example files and test cases

---

## License & Support

This project is a proof-of-concept demonstration. For production use, ensure proper security reviews and compliance with relevant regulations.

### Support Channels

- Documentation: This file and inline code comments
- Issues: GitHub issue tracker
- Examples: `examples/` and `BackupFiles/` directories

### Version History

- **v1.0**: Initial proof-of-concept with basic NL-to-SQL functionality
- **v1.1**: Added multi-agent workflow and PostgreSQL persistence
- **v1.2**: Enhanced security guardrails and error handling

---

*Last Updated: 2026-03-31*
