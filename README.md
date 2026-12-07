# FinnacleDesk

**An AI-powered employee service desk for finance policy and expense claim management**

FinnacleDesk is an intelligent assistant that helps FinWorks Pvt. Ltd. employees with finance policy questions and expense reimbursement claims. It uses Google's Gemini AI with tool-calling capabilities to provide verified answers from the company handbook, process receipt images, and manage the approval workflow.

---

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Setup and Installation](#setup-and-installation)
- [Usage](#usage)
- [Key Components](#key-components)
- [Module Overview](#module-overview)
- [Testing](#testing)
- [CI/CD and Evaluations](#cicd-and-evaluations)
- [Security Features](#security-features)
- [Development](#development)
- [Documentation](#documentation)
- [License and Disclaimer](#license-and-disclaimer)

---

## Features

### 🤖 AI-Powered Q&A
- Natural language interface powered by Google Gemini 2.0 Flash
- Semantic search through company finance handbook using ChromaDB vector database
- Citation verification with confidence scoring
- Hallucination detection for rule IDs

### 📸 Receipt Processing
- OCR (Optical Character Recognition) for receipt images
- Automatic extraction of vendor, date, amount, and category
- Instruction injection detection on receipts
- Duplicate claim detection

### ⚖️ Rule-Based Decision Engine
- Automatic approval for straightforward claims under AUTO-001
- Three-rule validation system (FIN-001, FIN-003, FIN-008)
- Grade-based meal limits
- Submission deadline enforcement

### 👔 Manager Approval Workflow
- Cryptographically signed approval links with HMAC-SHA256
- Time-limited approval tokens (48-hour expiry)
- Once-only decision recording with transaction safety
- Web-based approval interface

### 🔒 Security & Guardrails
- Input validation and sanitization
- Prompt injection prevention
- Authorization checks for employee operations
- Secure key storage with file permissions
- Database foreign key constraints

### 📊 Observability
- LangSmith tracing integration
- Step-by-step execution logs
- Token usage tracking
- Performance metrics

---

## Technology Stack

### Backend
- **Python 3.12+** - Core runtime
- **FastAPI** - Web framework with async support
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

### AI & ML
- **Google Gemini 2.0 Flash** - Large language model
- **LangGraph** - Agent workflow orchestration
- **ChromaDB** - Vector database for semantic search
- **LangSmith** - Tracing and observability

### MCP (Model Context Protocol)
- **FastMCP** - Custom MCP server implementation
- Tool-based architecture for handbook search and claims retrieval

### Data Storage
- **SQLite** - Relational database for claims and approvals
- **CSV** - Employee and rule configuration data

### Frontend
- **React** (compiled) - Single-page application
- **Vite** - Build tool

### Testing & CI
- **pytest** - Testing framework
- **GitHub Actions** - Continuous integration
- **Model replay mode** - Cost-free evaluation testing

---

## Project Structure

```
FinnacleDesk/
├── .github/
│   └── workflows/
│       └── evals.yml              # CI: runs tests & evals on push
│
├── .kiro/                          # Kiro AI assistant configuration
│   └── steering/
│       └── core-workflow-cr.md    # G.U.I.D.E. classroom workflow
│
├── chroma_data/                    # ChromaDB vector database (created by build_index.py)
│
├── data/                           # Configuration and employee data
│   ├── employees.csv               # Employee roster with grades
│   ├── rule_card.csv               # Finance policy rule parameters
│   └── claims.db                   # SQLite database (created at runtime)
│
├── evals/                          # Evaluation scenarios and recordings
│   ├── recordings/                 # Gemini responses for replay mode
│   ├── scenarios.yaml              # Test cases for automated evals
│   ├── test_evals.py               # Evaluation runner
│   └── conftest.py                 # Pytest configuration for evals
│
├── finnacle_mcp_server/            # MCP server (separate process)
│   ├── __init__.py
│   ├── __main__.py
│   └── server.py                   # FastMCP tool definitions
│
├── guide-docs/                     # G.U.I.D.E. methodology documents
│   ├── audit.md                    # Development audit trail
│   ├── guide-state.md              # Current module state
│   ├── discover/                   # Requirements and planning phase
│   │   ├── requirements/
│   │   ├── user-stories/
│   │   └── plans/
│   └── build/                      # Implementation phase
│       └── plans/
│
├── guide-history/                  # Historical module documentation
│
├── handbook/                       # Company policy documents
│   └── finance-policy.md           # FinWorks Finance Policy (source for search)
│
├── labs/                           # Experimental code and learning exercises
│
├── receipts/                       # Sample receipt images for testing
│
├── tests/                          # Unit and integration tests
│   ├── test_module1.py
│   ├── test_module2.py
│   ├── test_module3a.py
│   ├── test_module3b.py
│   ├── test_module4.py
│   ├── test_module5.py
│   └── test_module6.py
│
├── ui/                             # React frontend (compiled)
│   ├── assets/                     # JavaScript and CSS bundles
│   └── index.html                  # Single-page application entry
│
├── .env                            # Environment variables (not in git)
├── .env.example                    # Template for environment setup
├── .gitignore
│
├── agent.py                        # LangGraph agent (Module 3b)
├── approvals.py                    # Manager approval workflow (Module 5)
├── approval_pages.py               # FastAPI routes for approval UI
├── app_now.py                      # Testable time for APP_NOW
├── ask.py                          # CLI for testing conversations
├── build_index.py                  # Builds ChromaDB handbook index
├── check.py                        # Setup validation script
├── claims_store.py                 # SQLite database interface (Module 4)
├── claim_decision.py               # Decision engine with guardrails (Module 4)
├── claim_rules.py                  # Student-implemented three rules (Module 4)
├── gemini_client.py                # Google Gemini API wrapper
├── guard.py                        # Pre-AI security checks
├── handler.py                      # Main message router
├── handbook_search.py              # Semantic search with ChromaDB (Module 2)
├── links.py                        # Signed approval links (Module 5)
├── main.py                         # FastAPI application entry point
├── mcp_runtime.py                  # MCP session lifecycle management
├── model_mode.py                   # Live/record/replay mode for testing
├── model_tools.py                  # MCP tool calling helpers (Module 3b)
├── receipt_flow.py                 # Receipt upload workflow (Module 4)
├── receipt_reader.py               # OCR with Gemini Vision (Module 4)
├── tools_check.py                  # MCP tool validation
│
├── pyproject.toml                  # Python dependencies and config
├── uv.lock                         # Locked dependency versions
├── README.md                       # This file
└── SETUP.md                        # Detailed setup instructions
```

---

## Setup and Installation

See [SETUP.md](SETUP.md) for detailed setup instructions.

### Quick Start

1. **Prerequisites**: Python 3.12+, [uv package manager](https://docs.astral.sh/uv/)

2. **Clone and navigate**:
   ```bash
   git clone <repository-url>
   cd FinnacleDesk
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your Gemini and LangSmith API keys
   ```

4. **Install dependencies**:
   ```bash
   uv sync
   ```

5. **Build handbook index**:
   ```bash
   uv run build_index.py
   ```

6. **Verify setup**:
   ```bash
   uv run check.py
   ```

7. **Start server**:
   ```bash
   uv run main.py
   ```

8. **Open browser**: http://127.0.0.1:8000

---

## Usage

### Web Interface

1. Open http://127.0.0.1:8000 in your browser
2. Select your employee identity from "Who am I" dropdown
3. Type questions or upload receipt images
4. View answers with citations, confidence scores, and step-by-step execution

### Command Line Interface

**Ask a question**:
```bash
uv run ask.py "What is my meal limit?" --as E012
```

**Continue a conversation**:
```bash
uv run ask.py "What about Grade 3?" --as E012 --continue
```

**Upload a receipt**:
```bash
uv run ask.py --image receipts/RC-01.png --as E012
```

### Manager Approval

**List pending approvals**:
```bash
uv run approvals.py list
```

**Approve/reject via link** (from email or terminal output):
```bash
uv run approvals.py decide "<approval-link-or-token>"
```

---

## Key Components

### Agent (LangGraph)

**File**: `agent.py`

A LangGraph StateGraph with model and tool steps:
- **Model step**: Gemini decides which tools to call based on user message
- **Tool step**: Executes requested tools via MCP server
- **Routing edge**: Continues calling tools until model provides final answer (max 4 AI calls)

State includes messages, tool calls, usage metrics, and step logs.

### Handler

**File**: `handler.py`

The central message router that:
1. Verifies employee identity against `employees.csv`
2. Routes receipt images to `receipt_flow`
3. Checks `guard.refusal_for()` before any AI call
4. Handles claim confirmation/correction/cancellation
5. Runs `agent.answer()` with fresh MCP session
6. Adds handbook citations with confidence scoring
7. Appends claim reminders for pending confirmations

### Receipt Flow

**Files**: `receipt_flow.py`, `receipt_reader.py`

Receipt processing workflow:
- **OCR**: Gemini Vision extracts vendor, date, amount, category
- **Injection detection**: Flags suspicious instructions in receipt text
- **Claim creation**: Stores extracted data in SQLite with status `waiting_confirm`
- **Confirmation**: User can confirm, correct, or cancel
- **Decision**: Calls `claim_decision.decide()` to approve, refuse, or route to manager

### Decision Engine

**Files**: `claim_decision.py`, `claim_rules.py`

Two-layer decision system:

**Student rules** (in `claim_rules.py`):
- **FIN-001**: Meal limit by employee grade
- **FIN-003**: Submission deadline (30 days)
- **FIN-008**: Duplicate detection (same vendor + date)

**Desk guardrails** (in `claim_decision.py`):
- **AUTO-001**: Automatic approval only if:
  - Category is "meal"
  - Amount ≤ automatic approval limit
  - No instruction injection in receipt text

Returns decision (`approved`, `refused`, `manager_review`), deciding rule, and detailed check results.

### Manager Approval

**Files**: `approvals.py`, `links.py`, `approval_pages.py`

Secure approval workflow:
- **Signed links**: HMAC-SHA256 tokens with claim_id, decision, expiry, signature
- **Expiry**: 48-hour time limit (real clock, not APP_NOW)
- **Once-only**: Transaction-safe decision recording prevents double-approval
- **Key management**: 32-byte key created on first use, stored with 0600 permissions
- **Web UI**: Manager views claim details and clicks Approve/Reject

### Handbook Search

**Files**: `handbook_search.py`, `build_index.py`

Semantic search with citation verification:
- **ChromaDB**: Vector database with Gemini embeddings
- **Top-k retrieval**: Returns up to 5 best-matching passages
- **Citation extraction**: Identifies rule IDs (e.g., FIN-001) in model's answer
- **Confidence scoring**: "Verified" (≥0.7), "Partial" (<0.7), or "Unsure" (no citations)
- **Hallucination detection**: Logs rule IDs not found in search results

### MCP Server

**Files**: `finnacle_mcp_server/server.py`, `mcp_runtime.py`

Tool-based architecture using Model Context Protocol:

**Tools**:
- `search_handbook(question)`: Returns handbook passages as JSON
- `get_my_expense_claims()`: Returns claims for asker_id (from request meta, not model)

**Runtime**:
- Each message gets a fresh MCP session in its own event loop
- Worker thread isolates async context from FastAPI's event loop
- Tracing context copied to preserve LangSmith traces
- MCP server runs as separate process with full environment

### Security Guards

**File**: `guard.py`

Pre-AI refusal checks:
- Pattern matching for harmful input
- Authorization verification
- Prompt injection prevention

Prevents AI calls for clearly out-of-scope or malicious requests.

### Model Modes

**File**: `model_mode.py`

Three operating modes:
- **live**: Normal operation, calls Gemini API
- **record**: Calls API and saves responses to `evals/recordings/`
- **replay**: Loads recorded responses, no API calls (for CI)

Controlled by `MODEL_MODE` environment variable.

---

## Module Overview

FinnacleDesk was built incrementally through six modules following the G.U.I.D.E. AI-SDP methodology:

### Module 1: Foundation
- FastAPI web server with chat endpoint
- Employee verification via CSV
- Basic Gemini integration with LangSmith tracing
- React UI for conversations

### Module 2: Handbook Search
- ChromaDB vector database setup
- Semantic search with Gemini embeddings
- Citation extraction and verification
- Confidence scoring (verified/partial/unsure)
- Hallucination detection for rule IDs

### Module 3a: MCP Tools
- FastMCP server with `search_handbook` tool
- `get_my_expense_claims` tool (asker_id in meta)
- MCP runtime with session lifecycle management

### Module 3b: LangGraph Agent
- StateGraph with model and tool steps
- Tool calling loop with MAX_AI_CALLS limit
- Step logging and usage metrics
- Integration with MCP tools

### Module 4: Claims & Receipts
- SQLite database schema (claims, checks, approval_requests)
- Receipt OCR with Gemini Vision
- Claim confirmation workflow
- Three-rule decision system (claim_rules.py)
- Desk guardrails for AUTO-001
- Duplicate detection (FIN-008)

### Module 5: Manager Approvals
- HMAC-SHA256 signed approval links
- Secure key generation and storage
- Transaction-safe decision recording
- Web UI for approvals (approval_pages.py)
- Status tracking for employees

### Module 6: Evaluations & CI
- Scenario definitions in `evals/scenarios.yaml`
- Recorded responses for replay testing
- Automated evaluation metrics (pass rate, hallucination rate, cost, latency)
- GitHub Actions workflow for CI
- MODEL_MODE=replay for cost-free testing

---

## Testing

### Unit and Integration Tests

Run all tests:
```bash
uv run pytest
```

Run specific module:
```bash
uv run pytest tests/test_module4.py
```

With coverage:
```bash
uv run pytest --cov
```

### Evaluations

Run evaluations in replay mode (no API calls):
```bash
MODEL_MODE=replay uv run pytest evals
```

Run in live mode (calls Gemini, creates new recordings):
```bash
MODEL_MODE=live uv run pytest evals
```

### Validation Script

Check setup and configuration:
```bash
uv run check.py
```

---

## CI/CD and Evaluations

### GitHub Actions Workflow

**File**: `.github/workflows/evals.yml`

Runs on every push:
1. Sets up Python 3.12
2. Installs dependencies with uv
3. Runs unit tests: `pytest tests/`
4. Runs evaluations: `MODEL_MODE=replay pytest evals/`

No API keys needed in CI because replay mode uses pre-recorded responses.

### Evaluation Scenarios

**File**: `evals/scenarios.yaml`

Defines test cases with:
- Employee ID and input message
- Expected outcomes (reply substring, decision, rule_id)
- Recording file for replay mode

**Metrics tracked**:
- Task success rate (did it produce the expected outcome?)
- Hallucination rate (rule IDs not in search results)
- Average cost (input/output tokens)
- Average latency (seconds per request)

### Adding New Scenarios

1. Write scenario in `evals/scenarios.yaml`
2. Run `MODEL_MODE=record uv run pytest evals` to record Gemini response
3. Commit scenario and recording
4. CI will replay on every push

---

## Security Features

### Authorization
- Employee ID required for all requests
- Verification against `employees.csv`
- MCP tools receive asker_id in meta, not from model
- Model cannot access other employees' claims

### Prompt Injection Prevention
- Pre-AI guard checks with pattern matching
- Receipt text analyzed for instruction-giving phrases
- Suspicious instructions flagged in claim data
- Claims with injections routed to manager review

### Cryptographic Security
- HMAC-SHA256 for approval link signatures
- 32-byte random key with 0600 file permissions
- Key created on first use, never leaves `approvals.py`
- Expiry timestamp included in signature

### Database Safety
- Foreign key constraints enforced
- Transaction-safe decision recording
- Once-only approval with guarded UPDATE
- Proper connection lifecycle management

### Input Validation
- Pydantic models for all API requests
- MCP tool input validation with BaseModel
- File upload size limits
- SQL parameterized queries

---

## Development

### Environment Variables

**File**: `.env` (copy from `.env.example`)

```env
GEMINI_API_KEY=your_gemini_api_key
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
MODEL_MODE=live
APP_NOW=                              # Optional: override time for testing
```

### Code Style

- Python 3.12+ with type hints where helpful
- Docstrings for public functions
- Comments explaining "why", not "what"
- 100-character line length recommended
- Black-compatible formatting

### Adding a New Rule

1. Add parameters to `data/rule_card.csv`
2. Implement check in `claim_rules.py`
3. Update rule passages in `handbook/finance-policy.md`
4. Rebuild handbook index: `uv run build_index.py`
5. Add tests in `tests/test_module4.py`
6. Add eval scenarios in `evals/scenarios.yaml`

### Adding a New MCP Tool

1. Define `@mcp.tool()` in `finnacle_mcp_server/server.py`
2. Write docstring describing inputs and outputs (for the model)
3. Use Pydantic for input validation
4. Access `asker_id` from `ctx.request_context.meta` if needed
5. Add tool calling logic in `model_tools.py` if special handling needed
6. Add tests

### Debugging

**Enable detailed logs**:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Check LangSmith traces**:
1. Visit https://smith.langchain.com
2. Select "finnacledesk" project
3. Click on individual traces to see step-by-step execution

**Test MCP tools directly**:
```bash
uv run tools_check.py
```

**Inspect database**:
```bash
sqlite3 data/claims.db
.tables
SELECT * FROM claims;
.exit
```

---

## Documentation

Comprehensive documentation is available in separate files:

### 📐 [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)
Visual system architecture with **Mermaid diagrams** including:
- High-level system architecture
- Detailed component architecture
- Chat message data flow (sequence diagram)
- Receipt upload and decision flow (sequence diagram)
- Manager approval workflow (sequence diagram)
- LangGraph agent state machine
- Security architecture
- Database schema (ERD)
- CI/CD and evaluation flow
- Module progression timeline
- Technology stack mindmap

### 🏗️ [ARCHITECTURE.md](ARCHITECTURE.md)
Detailed technical architecture document covering:
- Component architecture (deep dive into every layer)
- Data architecture (complete data flows)
- Security architecture (threat model and controls)
- AI & ML architecture (model selection, prompts, embeddings)
- Technology decisions (why FastAPI, SQLite, ChromaDB, etc.)
- Deployment architecture (local, production, Docker)
- Performance considerations (latency, concurrency, memory)
- Future architecture (multi-tenant, real-time, compliance)

### 📖 [SETUP.md](SETUP.md)
Step-by-step setup instructions:
- Prerequisites and installation
- API key configuration
- Building the handbook index
- Verification and troubleshooting
- Module 2 setup (handbook search)

---

## License and Disclaimer

**FinWorks Pvt. Ltd.** is a fictional company. All policy rules, expense limits, employee names, and approver identities are invented for a training course.

**This software is provided for educational purposes.** It is not legal, financial, or compliance advice. The rules, limits, and decision logic are examples only and should not be used for actual expense reimbursement systems without proper review by domain experts.

**Security note**: While this project demonstrates security best practices (HMAC signatures, input validation, authorization checks), a production deployment would require additional hardening including:
- HTTPS/TLS for all communications
- Rate limiting and DDoS protection
- Comprehensive audit logging
- Database backup and disaster recovery
- Security testing and penetration testing
- Compliance with data protection regulations

---

## Contributing

This is a classroom project built following the G.U.I.D.E. AI-SDP methodology. See `guide-docs/` for the development audit trail and methodology documentation.

---

## Acknowledgments

Built with:
- [Google Gemini](https://ai.google.dev/) - Large language model
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [LangGraph](https://github.com/langchain-ai/langgraph) - Agent orchestration
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [LangSmith](https://smith.langchain.com/) - Observability
- [FastMCP](https://github.com/jlowin/fastmcp) - MCP server framework
- [uv](https://docs.astral.sh/uv/) - Package manager

---

**FinnacleDesk** - Finance help, automatically intelligent.
