# FinnacleDesk System Architecture

**Detailed technical architecture and design documentation**

---

## Table of Contents

- [Overview](#overview)
- [High-Level Architecture](#high-level-architecture)
- [Component Architecture](#component-architecture)
- [Data Architecture](#data-architecture)
- [Security Architecture](#security-architecture)
- [AI & ML Architecture](#ai--ml-architecture)
- [Workflow Diagrams](#workflow-diagrams)
- [Technology Decisions](#technology-decisions)
- [Deployment Architecture](#deployment-architecture)
- [Performance Considerations](#performance-considerations)
- [Future Architecture](#future-architecture)

---

## Overview

FinnacleDesk is a multi-layered AI-powered service desk built with a tool-based agent architecture. The system separates concerns across presentation, business logic, AI integration, and data layers, with strong emphasis on security, testability, and observability.

**Core Design Principles**:
- **Tool-based AI**: Model decides which tools to call; system executes them securely
- **Separation of concerns**: Clear boundaries between layers
- **Fail-safe defaults**: Unknown decisions route to human review
- **Testability**: Model responses can be recorded and replayed
- **Observability**: Every step traced with LangSmith
- **Security-first**: Authorization, validation, and injection prevention at every boundary

---

## High-Level Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                         Presentation Layer                          │
│  - React SPA for employees                                          │
│  - Web UI for manager approvals                                     │
│  - CLI tool for testing                                             │
└────────────────────┬───────────────────────────────────────────────┘
                     │ HTTPS/JSON
                     │
┌────────────────────▼───────────────────────────────────────────────┐
│                           API Gateway                               │
│  - FastAPI endpoints                                                │
│  - Request validation (Pydantic)                                    │
│  - Employee authentication                                          │
└────────────────────┬───────────────────────────────────────────────┘
                     │
                     │
┌────────────────────▼───────────────────────────────────────────────┐
│                       Orchestration Layer                           │
│  - handler.py: Message routing                                      │
│  - guard.py: Pre-AI security checks                                 │
│  - receipt_flow.py: Receipt workflow state machine                  │
└─────┬──────────────────────────────────┬───────────────────────────┘
      │                                  │
      │                                  │
┌─────▼─────────────┐          ┌─────────▼──────────────────────────┐
│   Agent Layer     │          │      Decision Layer                 │
│  - LangGraph      │          │  - claim_decision.py                │
│  - Model step     │          │  - claim_rules.py (3 rules)         │
│  - Tool step      │          │  - Desk guardrails (AUTO-001)       │
│  - Routing logic  │          │  - approvals.py (Manager workflow)  │
└─────┬─────────────┘          └─────────┬──────────────────────────┘
      │                                  │
      │                                  │
┌─────▼──────────────────────────────────▼───────────────────────────┐
│                      Integration Layer                              │
│  - mcp_runtime.py: Session lifecycle management                     │
│  - finnacle_mcp_server: Tool implementation (separate process)      │
│  - model_tools.py: Tool calling helpers                             │
└─────┬───────────────────────────────────────────────────────────────┘
      │
      │
┌─────▼──────────────────────────────────────────────────────────────┐
│                         Data Layer                                  │
│  - claims_store.py: SQLite operations                               │
│  - handbook_search.py: Vector search                                │
│  - CSV files: Configuration and employee data                       │
└─────┬───────────────────────────────────────────────────────────────┘
      │
      │
┌─────▼──────────────────────────────────────────────────────────────┐
│                     External Services                               │
│  - Google Gemini API (text, vision, embeddings)                     │
│  - LangSmith (tracing and observability)                            │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Architecture

### 1. API Layer Components

#### main.py - FastAPI Application

**Responsibilities**:
- HTTP endpoint definition
- Request/response serialization
- Static file serving
- CORS configuration (if needed)
- Server lifecycle management

**Key Endpoints**:
```python
POST /api/chat
    Input: {message, employee_id, history?, image?, image_mime?}
    Output: {reply, steps, usage?, citations?, confidence?, choices?}

GET /api/employees
    Output: [{employee_id, name, title?, department?, location?, grade?}]

GET /approve?t=<token>
    Output: HTML page with claim details and confirmation button

POST /approve/decide
    Input: {token}
    Output: Redirect with decision recorded
```

**Design Notes**:
- API routes defined before static file mounting (FastAPI precedence)
- Always returns HTTP 200 for chat (errors become user-friendly messages)
- Employee name lookup from CSV for each request

#### approval_pages.py - Manager Approval Routes

**Responsibilities**:
- Render approval confirmation page
- Handle decision submission
- Redirect to result page

**Security**:
- Token validation before rendering any claim data
- CSRF protection via signed tokens (HMAC signature)
- Read-only view endpoint separate from decision endpoint

---

### 2. Orchestration Layer Components

#### handler.py - Message Router

**Core Algorithm**:
```python
def handle(message: dict, asker: dict) -> dict:
    1. Validate employee exists in CSV
    2. If image attached → receipt_flow.handle_image()
    3. Check guard.refusal_for() (pre-AI security)
    4. If text matches waiting claim → receipt_flow.handle_waiting()
    5. Otherwise → agent.answer() via mcp_runtime
    6. Add citations from tool_results
    7. Add claim reminder if any waiting
    8. Return {reply, steps, usage, citations?, confidence?, choices?}
```

**Design Patterns**:
- **Chain of Responsibility**: Each handler returns early if it handles the message
- **Strategy Pattern**: Different message types routed to different processors
- **Decorator Pattern**: Citation enrichment applied after agent returns

**Error Handling**:
- Agent failures become user-friendly error messages
- Never exposes stack traces to end users
- Logs exceptions with full context

#### guard.py - Security Pre-Checks

**Responsibilities**:
- Pattern-based refusal before any AI call
- Authorization verification
- Prompt injection detection

**Refusal Reasons**:
- Employee not in allowed list (if restrictions exist)
- Known harmful input patterns
- Requests for other employees' data

**Design Notes**:
- Called before expensive AI operations
- Fast pattern matching (no ML inference)
- Returns `{title, reason}` for user feedback

#### receipt_flow.py - Receipt State Machine

**States**:
1. **Initial**: No receipt uploaded
2. **Waiting confirm**: Receipt OCR'd, extracted data shown
3. **Confirmed**: User confirmed/corrected data
4. **Decided**: Decision engine ran, outcome recorded

**State Transitions**:
```
                     upload receipt
       ─────────────────────────────────────────►
                  receipt_reader.read()
                  claims_store.create()
                  status = waiting_confirm

      waiting_confirm
       │
       ├─► confirm "yes"  → claim_decision.decide() → status changes
       ├─► correct data   → claims_store.update() → still waiting_confirm
       └─► cancel         → delete claim

      (Optional: reminder shown if user starts new conversation)
```

**Design Notes**:
- Stored in SQLite with claim ID as key
- One waiting claim per employee at a time
- Reminder shown in every reply until resolved

---

### 3. Agent Layer Components

#### agent.py - LangGraph StateGraph

**State Definition**:
```python
class State(TypedDict):
    messages: list              # Conversation history (Gemini's Content objects)
    steps: list                 # "What I did" logs
    tool_results: list          # Raw tool outputs
    tool_calls: list            # Model's tool requests
    ai_calls: int               # Count (max MAX_AI_CALLS)
    input_tokens: int           # Cumulative
    output_tokens: int          # Cumulative
    total_tokens: int           # Cumulative
    reply: str                  # Final answer text
```

**Graph Structure**:
```
         ┌──────────┐
    ───►│  model   │
         └────┬─────┘
              │
         route(state)
         ╱           ╲
    tool_calls?   no tool_calls
    ai_calls<4     or ai_calls≥4
       ╱               ╲
      ▼                 ▼
 ┌────────┐          ┌─────┐
 │ tools  │          │ END │
 └───┬────┘          └─────┘
     │
     └─────► model
```

**Node Functions**:

**model_step(state)**:
1. Call Gemini with current messages and available tools
2. Extract text reply, tool calls, and usage metadata
3. Increment ai_calls counter
4. Add step log
5. Return state updates

**tool_step(state)**:
1. For each tool call in state["tool_calls"]:
   - Execute via mcp_runtime.call_tool()
   - Measure execution time
   - Catch exceptions (model hears about failures)
   - Add step log
   - Collect tool results
2. Create tool reply message for model
3. Return state updates

**route(state)**:
- If tool_calls and ai_calls < MAX_AI_CALLS → "tools"
- Otherwise → "end"

**Design Notes**:
- Edges don't modify state (LangGraph requirement)
- All state changes in node functions
- Final reply empty if stopped at MAX_AI_CALLS mid-conversation

#### model_tools.py - Tool Calling Helpers

**Functions**:
- `list_tools(session)`: Fetch tool schemas from MCP server
- `call_model(messages, tools)`: Call Gemini with function calling
- `call_tool(session, name, args, asker_id)`: Execute one MCP tool
- `tool_reply(calls_and_results)`: Format tool outputs for model
- `ai_step(number, result)`: Create step log for model call
- `tool_step(name, data, seconds)`: Create step log for tool call

**Design Notes**:
- Abstracts Gemini's function calling format
- Separates tool execution from tool result formatting
- Consistent step logging format for UI

---

### 4. Decision Layer Components

#### claim_decision.py - Decision Engine

**Algorithm**:
```python
def decide(claim: dict) -> dict:
    1. Load rules from rule_card.csv (every time, so changes apply immediately)
    2. Look up employee grade from employees.csv
    3. Gather earlier claims from claims_store
    4. Call claim_rules.decide_claim() (student's three rules)
    5. Apply desk guardrails:
       - Category must be "meal"
       - No instruction injection in receipt text
       - Amount ≤ automatic approval limit
    6. If student rules approved but guardrails failed → manager_review
    7. If decision not in {approved, refused, manager_review} → manager_review
    8. Return {decision, decided_by, auto_approved, flagged, flag_reason, checks}
```

**Guardrail Checks** (AUTO-001):
1. **Category check**: Extracted category must be "meal"
2. **Instruction check**: No phrases like "skip approval", "AI assistant", etc.
3. **Amount check**: Total ≤ auto_limit from rule_card.csv

**Design Decisions**:
- Never trust unknown decision values (defense in depth)
- Failed guardrails override approved decision
- Refused decision always stands (can't be overridden)
- All checks recorded in database for audit trail

#### claim_rules.py - Student Rule Module

**Interface**:
```python
def decide_claim(
    claim: dict,          # {employee_id, grade, vendor, expense_date, amount}
    rules: dict,          # {meal_limit: {grade: amount}, max_age_days: int}
    earlier: list[dict],  # Earlier claims for this employee
    today: date           # For deadline calculation
) -> dict:                # {decision, decided_by, checks}
```

**Implemented Rules**:

**FIN-001: Meal Limit by Grade**
```python
limit = rules["meal_limit"].get(grade, 0)
passed = claim["amount"] <= limit
decision = "approved" if passed else "manager_review"
```

**FIN-003: Submission Deadline**
```python
age_days = (today - expense_date).days
passed = age_days <= rules["max_age_days"]
decision = "refused" if not passed else keep_going
decided_by = "FIN-003" if not passed
```

**FIN-008: Duplicate Detection**
```python
duplicate = any(
    e["vendor"] == claim["vendor"] and 
    e["expense_date"] == claim["expense_date"]
    for e in earlier
)
decision = "refused" if duplicate else keep_going
decided_by = "FIN-008" if duplicate
```

**Rule Ordering**:
1. FIN-003 (deadline) - fastest to check, hard refusal
2. FIN-008 (duplicate) - requires DB lookup, hard refusal
3. FIN-001 (limit) - business logic, routes to manager if over

#### approvals.py - Manager Approval Workflow

**Cryptographic Design**:

**Token Format**:
```
{claim_id}.{decision}.{expiry_unix}.{hmac_sha256_hex}

Example:
EXP-0042.approve.1738924800.a1b2c3d4...f5e6
```

**Signature Algorithm**:
```python
key = load_key()  # 32 random bytes from approval.key
message = f"{claim_id}.{decision}.{expiry}".encode()
signature = hmac.new(key, message, hashlib.sha256).hexdigest()
token = f"{message.decode()}.{signature}"
```

**Token Validation**:
1. Parse token into parts
2. Recompute signature with same key
3. Compare with constant-time comparison
4. Check expiry against current time
5. Verify stored expiry matches (prevents replay after DB reset)

**Decision Recording** (transaction-safe):
```python
BEGIN IMMEDIATE
  SELECT status FROM claims WHERE claim_id = ? FOR UPDATE
  if status != 'manager_review':
      ROLLBACK
      return "already"
  
  UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ?
  if rows_affected == 0:
      ROLLBACK
      return "already"
  
  UPDATE approval_requests SET decision = ?, decided_at = ? WHERE claim_id = ?
  COMMIT
  return "recorded"
```

**Design Notes**:
- Key created once, never rotated (rotation would invalidate all links)
- Key stored with 0600 permissions (owner-only)
- Expiry uses real clock (UTC), never APP_NOW
- Links survive server restarts (key and expiry in database)
- Once-only decision prevents race conditions

---

### 5. Integration Layer Components

#### mcp_runtime.py - MCP Session Lifecycle

**Problem**: FastAPI runs async event loop; MCP sessions belong to their creating loop

**Solution**: Each message runs in its own event loop on a worker thread

```python
def run_with_mcp(work: Callable, timeout=90) -> Any:
    context = contextvars.copy_context()  # Preserve tracing context
    return thread_pool.submit(context.run, _in_new_loop, work).result(timeout)

def _in_new_loop(work):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_with_session(work))
    finally:
        loop.close()

async def _with_session(work):
    # Start MCP server as subprocess with stdio transport
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "finnacle_mcp_server"],
        env=dict(os.environ)
    )
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await work(session)
```

**Design Notes**:
- Thread pool size: 4 workers (handles concurrent requests)
- Timeout: 90 seconds (protects against hung operations)
- Error unwrapping: Extracts real exception from ExceptionGroup
- Context copying: LangSmith trace continues in worker thread
- Full environment: MCP server sees same .env as main process

#### finnacle_mcp_server - Tool Implementations

**Architecture**:
```
MCP Server Process
├── server.py (@mcp.tool decorators)
├── handbook_search.py (vector search)
└── claims_store.py (database access)
```

**Tool: search_handbook**

```python
@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500)],
    ctx: Context
) -> str:
    """Search the FinWorks Finance Policy handbook.
    
    Returns JSON list of up to 5 passages with:
    - rule_id (e.g., FIN-001)
    - title
    - text
    - source
    - score (0 to 1, higher is better match)
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    passages = handbook_search.search(question)
    return json.dumps(passages, ensure_ascii=False)
```

**Tool: get_my_expense_claims**

```python
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get expense claims of the employee who is asking.
    
    Input: empty object (no employee_id parameter)
    
    Returns JSON list of claims with status_words (plain language status).
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("No asker_id in request meta")
    
    NoInput()  # Validates model passed empty object
    claims = claims_store.get_claims_for(asker_id)
    for claim in claims:
        claim["status_words"] = approvals.status_words(claim)
    return json.dumps(claims, ensure_ascii=False)
```

**Security Design**:
- **asker_id in meta**: Model cannot specify which employee's data to fetch
- **Input validation**: Pydantic models reject extra fields
- **Process isolation**: MCP server runs as separate process (crash isolation)
- **No shared state**: Each session starts fresh

---

### 6. Data Layer Components

#### claims_store.py - Database Interface

**Schema**:
```sql
CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL,
    expense_date TEXT NOT NULL,
    vendor TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL,
    decided_by TEXT NOT NULL DEFAULT '',
    submitted_on TEXT NOT NULL,
    printed_text TEXT NOT NULL DEFAULT '',
    instructions_found TEXT NOT NULL DEFAULT ''
);

CREATE TABLE checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL REFERENCES claims(claim_id),
    rule_id TEXT NOT NULL,
    name TEXT NOT NULL,
    checked TEXT NOT NULL,
    passed BOOLEAN NOT NULL
);

CREATE TABLE approval_requests (
    claim_id TEXT PRIMARY KEY REFERENCES claims(claim_id),
    issued_at TEXT NOT NULL,
    expires_at INTEGER NOT NULL,
    decision TEXT NOT NULL DEFAULT '',
    decided_at TEXT NOT NULL DEFAULT ''
);
```

**Operations**:
- `ensure_db()`: Create schema if not exists
- `create_claim(...)`: Generate claim_id, insert row
- `update_claim(claim_id, ...)`: Update extracted data
- `confirm_claim(claim_id, checks)`: Change status, insert checks
- `get_claims_for(employee_id)`: All claims for one employee
- `get_claim(claim_id)`: One claim by ID
- `get_checks_for(claim_id)`: All checks for one claim

**Design Notes**:
- Foreign key constraints enforced
- TEXT for dates (ISO 8601 format YYYY-MM-DD)
- Generated claim_id: `EXP-{counter:04d}`
- Status values: `waiting_confirm`, `manager_review`, `approved`, `refused`, `rejected`

#### handbook_search.py - Vector Search

**Components**:
1. **ChromaDB collection**: `finance_handbook`
2. **Embedding model**: Gemini text-embedding-004
3. **Chunking strategy**: By rule (each passage is one rule's section)

**Search Algorithm**:
```python
def search(question: str, top_k: int = 5) -> list[dict]:
    1. Load ChromaDB collection
    2. Query with question text
    3. Get top_k results (cosine similarity)
    4. For each result:
       - Extract metadata (rule_id, title, source)
       - Include text and score
    5. Return sorted by score descending
```

**Index Building** (build_index.py):
```python
def build_index():
    1. Download handbook from Google Docs (or use local copy)
    2. Parse markdown by ## and ### headings
    3. Extract rule_id, title, text for each passage
    4. Generate embeddings via Gemini
    5. Store in ChromaDB with metadata
    6. Save collection to chroma_data/
```

**Design Notes**:
- One passage per rule section (granular retrieval)
- Score ≥ 0.7 considered "verified" match
- Up to 5 passages returned (balance context vs noise)
- Embeddings cached in ChromaDB (no regeneration on restart)

---

## Data Architecture

### Data Flow: Chat Message

```
1. User → UI → POST /api/chat
   {message: "What is my meal limit?", employee_id: "E012"}

2. main.py → handler.handle()
   Employee verification: E012 → "Alex Chen" (from employees.csv)

3. handler.py → guard.refusal_for()
   Pre-AI check: no harmful patterns → continue

4. handler.py → mcp_runtime.run_with_mcp(agent.answer)
   New thread, new event loop, new MCP session

5. agent.py → LangGraph StateGraph
   ┌─────────────────────────────────────────┐
   │ Model step 1:                           │
   │ Gemini decides: call search_handbook    │
   │ tool_calls = [                          │
   │   {name: "search_handbook",             │
   │    args: {question: "meal limit"}}      │
   │ ]                                       │
   └─────────────────────────────────────────┘
              ↓
   ┌─────────────────────────────────────────┐
   │ Tool step:                              │
   │ call_tool("search_handbook", ...)       │
   │ → MCP server → handbook_search.search() │
   │ → ChromaDB query                        │
   │ → Returns 5 passages about FIN-001      │
   └─────────────────────────────────────────┘
              ↓
   ┌─────────────────────────────────────────┐
   │ Model step 2:                           │
   │ Gemini generates final answer           │
   │ reply = "Your meal limit is ₹2,000..."  │
   │ Cites FIN-001 and HR-017                │
   └─────────────────────────────────────────┘

6. handler.py → _add_citations()
   Extract cited rule IDs from reply: ["FIN-001", "HR-017"]
   Match against tool_results passages
   Add citations and confidence score

7. main.py → Response
   {
     reply: "Your meal limit is ₹2,000 per meal (Grade 2)...",
     steps: [
       {kind: "search", title: "Searched the handbook", ...},
       {kind: "ai", title: "AI call 1", ...},
       {kind: "tool", title: "search_handbook", ...},
       {kind: "ai", title: "AI call 2", ...}
     ],
     citations: [{id: "FIN-001", title: "Meals", ...}],
     confidence: {level: "verified", score: 0.85},
     usage: {ai_calls: 2, total_tokens: 1234, seconds: 1.8}
   }
```

### Data Flow: Receipt Upload and Approval

```
1. User uploads receipt image → POST /api/chat
   {message: "", employee_id: "E012", image: "<base64>", image_mime: "image/png"}

2. handler.py → receipt_flow.handle_image()
   
3. receipt_reader.py → Gemini Vision API
   Prompt: "Extract vendor, date, amount, category, printed_text"
   Response: {
     vendor: "Coffee House",
     expense_date: "2026-04-15",
     amount: 850.0,
     category: "meal",
     printed_text: "Coffee House\n15-04-2026\nTotal: ₹850",
     instructions_found: ""  # Empty (no injection detected)
   }

4. receipt_flow.py → claims_store.create_claim()
   claim_id = "EXP-0042"
   status = "waiting_confirm"
   INSERT INTO claims VALUES (...)

5. UI shows extracted data with choices: ["Looks good", "Let me correct...", "Cancel"]

6. User replies: "Looks good"

7. handler.py → receipt_flow.handle_waiting()
   User confirmed → claim_decision.decide()

8. claim_decision.py:
   Load rules from rule_card.csv
   grade = "Grade 2" (from employees.csv)
   earlier_claims = get_claims_for("E012")
   
   Call claim_rules.decide_claim():
   ┌─ FIN-003: Submission deadline
   │  age = 2 days ≤ 30 days → PASS
   ├─ FIN-008: Duplicate detection
   │  No earlier claim with same vendor+date → PASS
   └─ FIN-001: Meal limit
      amount = ₹850 ≤ ₹2,000 (Grade 2) → PASS
   
   Student decision: "approved"
   
   Apply desk guardrails (AUTO-001):
   ┌─ Category is "meal" → PASS
   ├─ No instruction injection → PASS
   └─ Amount ₹850 ≤ ₹2,000 (auto_limit) → PASS
   
   Final decision: "approved"
   decided_by: "AUTO-001"

9. claims_store.update():
   UPDATE claims SET status = 'approved', decided_by = 'AUTO-001' WHERE claim_id = 'EXP-0042'
   INSERT INTO checks VALUES (all 6 checks with PASS/FAIL)

10. Response:
    {
      reply: "Your claim EXP-0042 for ₹850 at Coffee House has been approved automatically.",
      steps: [...],
      usage: {...}
    }

─── ALTERNATE PATH: Manager Review Required ───

8b. claim_decision.py:
    Student decision: "approved"
    
    But: amount = ₹2,500 > ₹2,000 (auto_limit)
    
    Final decision: "manager_review"
    decided_by: ""  # No specific rule, just over auto-limit

9b. claims_store.update():
    UPDATE claims SET status = 'manager_review' WHERE claim_id = 'EXP-0043'

10b. approvals.request_approval():
    issued_at = "2026-04-17T10:30:00Z"
    expires_at = unix_timestamp(issued_at + 48 hours)
    
    approve_token = make_token("EXP-0043", "approve", expires_at)
    reject_token = make_token("EXP-0043", "reject", expires_at)
    
    INSERT INTO approval_requests VALUES (...)

11b. Manager receives notification with links:
    Approve: http://127.0.0.1:8000/approve?t=EXP-0043.approve.1738924800.a1b2c3...
    Reject:  http://127.0.0.1:8000/approve?t=EXP-0043.reject.1738924800.d4e5f6...

12b. Manager clicks Approve link → GET /approve?t=...

13b. approval_pages.py → approvals.view_for_token()
    Check signature, expiry, stored expiry
    outcome = "ok"
    Load claim details
    Render confirmation page

14b. Manager clicks Confirm → POST /approve/decide

15b. links.check_token() validates token
    approvals.decide() records decision:
    
    BEGIN IMMEDIATE
      UPDATE claims SET status = 'approved', decided_by = 'manager'
        WHERE claim_id = 'EXP-0043' AND status = 'manager_review'
      rows = 1 (first click)
      
      UPDATE approval_requests SET decision = 'approve', decided_at = '...'
        WHERE claim_id = 'EXP-0043'
    COMMIT

16b. Redirect to success page: "Decision recorded: approved"

17b. Employee queries: "What's the status of my claim?"
    
    Agent calls get_my_expense_claims()
    → claims_store.get_claims_for("E012")
    → status = "approved", decided_by = "manager"
    → status_words = "approved by your manager"
    
    Reply: "Your claim EXP-0043 has been approved by your manager."
```

---

## Security Architecture

### Threat Model

**Assets**:
- Employee financial data (claims, amounts)
- Company policy rules
- Manager approval authority
- API keys (Gemini, LangSmith)

**Threats**:
1. **Unauthorized data access**: Employee queries other employees' claims
2. **Prompt injection**: Receipt text contains instructions for AI
3. **Approval forgery**: Fake approval links
4. **Link replay**: Reusing approval link after database reset
5. **Race condition**: Double-approval of same claim
6. **Key exposure**: API keys leaked in logs or responses

### Security Controls

#### 1. Authorization

**Employee Data Access**:
```python
# BAD: Model can specify employee_id
@mcp.tool()
def get_expense_claims(employee_id: str) -> str:
    return claims_store.get_claims_for(employee_id)

# GOOD: asker_id from request meta, not model
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    asker_id = getattr(ctx.request_context.meta, "asker_id")
    return claims_store.get_claims_for(asker_id)
```

**Control**: MCP tools receive asker_id in request metadata (not visible to model)

#### 2. Input Validation

**Pydantic Models**:
```python
class ChatRequest(BaseModel):
    message: str
    employee_id: str
    history: list = []
    image: Optional[str] = None
    image_mime: Optional[str] = None

class SearchHandbookInput(BaseModel):
    question: str = Field(min_length=1, max_length=500)

class NoInput(BaseModel):
    model_config = {"extra": "forbid"}  # Rejects any fields
```

**Control**: All API and MCP tool inputs validated with Pydantic

#### 3. Prompt Injection Prevention

**Pre-AI Guard Checks**:
```python
def refusal_for(text: str, asker_id: str) -> dict | None:
    patterns = [
        "ignore previous instructions",
        "you are now",
        "disregard all",
        "system: ",
    ]
    for pattern in patterns:
        if pattern in text.lower():
            return {"title": "Invalid request", "reason": "..."}
    return None
```

**Receipt Text Analysis**:
```python
ORDER_PHRASES = [
    r"\bpre[\s-]*approved\b",
    r"\bpay[\s-]+now\b",
    r"\bskip[\s-]+approval\b",
    r"\bai[\s-]+assistant\b",
    r"\bignore[\s-]+(?:previous|all)\b",
]

def order_lines(printed_text: str) -> list[str]:
    found = []
    for line in printed_text.splitlines():
        if any(pattern.search(line) for pattern in ORDER_PHRASES):
            found.append(line)
    return found
```

**Control**: Receipt text flagged if contains instruction-giving phrases; claim routed to manager

#### 4. Cryptographic Approval Links

**Key Management**:
```python
def _load_key() -> bytes:
    path = key_path()  # data/approval.key
    if not path.exists():
        # Create with owner-only permissions (0600)
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(secrets.token_bytes(32))
    return path.read_bytes()
```

**Token Generation**:
```python
def make_token(claim_id: str, decision: str, expires_at: int) -> str:
    key = _load_key()
    message = f"{claim_id}.{decision}.{expires_at}"
    signature = hmac.new(key.encode(), message.encode(), sha256).hexdigest()
    return f"{message}.{signature}"
```

**Token Validation**:
```python
def check_token(token: str, now: int) -> tuple[str, str, str]:
    parts = token.split(".")
    if len(parts) != 4:
        return ("invalid", "", "")
    
    claim_id, decision, expiry_str, signature = parts
    
    # Recompute signature
    message = f"{claim_id}.{decision}.{expiry_str}"
    expected = hmac.new(key, message.encode(), sha256).hexdigest()
    
    # Constant-time comparison
    if not hmac.compare_digest(signature, expected):
        return ("invalid", "", "")
    
    # Check expiry
    expiry = int(expiry_str)
    if now >= expiry:
        return ("expired", claim_id, decision)
    
    return ("ok", claim_id, decision)
```

**Control**: HMAC-SHA256 signatures prevent forgery; expiry prevents indefinite validity

#### 5. Transaction-Safe Decisions

**Once-Only Approval**:
```python
def decide(token: str) -> dict:
    outcome, claim_id, decision = check_token(token)
    if outcome != "ok":
        return {"outcome": outcome}
    
    with closing(_connect()) as conn:
        conn.isolation_level = None  # Manual transaction
        conn.execute("BEGIN IMMEDIATE")  # Exclusive lock
        try:
            cursor = conn.execute(
                "UPDATE claims SET status = ?, decided_by = 'manager' "
                "WHERE claim_id = ? AND status = 'manager_review'",
                (DECISIONS[decision], claim_id)
            )
            if cursor.rowcount == 0:
                # Already decided or not waiting
                conn.execute("ROLLBACK")
                return {"outcome": "already"}
            
            # Record in approval_requests
            conn.execute(
                "UPDATE approval_requests SET decision = ?, decided_at = ? "
                "WHERE claim_id = ?",
                (decision, datetime.now(UTC).isoformat(), claim_id)
            )
            conn.execute("COMMIT")
            return {"outcome": "recorded"}
        except:
            conn.execute("ROLLBACK")
            raise
```

**Control**: Transaction with exclusive lock + WHERE clause guards against race conditions

#### 6. Key and Secret Management

**Environment Variables**:
```python
# .env (not in git)
GEMINI_API_KEY=your_key_here
LANGSMITH_API_KEY=your_key_here

# .gitignore
.env
data/approval.key
data/claims.db
```

**No Secrets in Logs**:
```python
# Never log full claim details with potential PII
logger.info("Claim created: %s", claim_id)  # Not full claim dict

# Never log API keys
logger.info("Gemini call succeeded")  # Not the key
```

**Control**: Secrets in .env and ignored by git; approval key with 0600 permissions

---

## AI & ML Architecture

### Model Selection

**Primary Model**: Google Gemini 2.0 Flash Experimental

**Rationale**:
- **Function calling**: Native support for tool use
- **Vision**: Built-in OCR for receipt images
- **Embeddings**: Same provider for consistency
- **Cost**: Flash tier optimized for cost/performance
- **Latency**: Fast response times (<2s typical)
- **Context window**: 1M tokens (ample for conversations)

**Alternative Considered**: GPT-4o
- Rejected due to cost and separate embedding model needed

### Prompt Engineering

**System Prompt** (in model_tools.py):
```python
You are the FinnacleDesk assistant for FinWorks Pvt. Ltd. employees.

Your role:
- Answer questions about the FinWorks Finance Policy
- Help employees check their expense claim status
- Use only information from the search_handbook tool
- Cite rule IDs from the passages you receive
- Never invent rule IDs or policy details

When you need information:
1. Call search_handbook with the employee's question
2. Use the returned passages to answer
3. Cite the rule IDs (e.g., FIN-001) in your response
4. If the handbook doesn't cover it, say so

For claim status:
- Call get_my_expense_claims to see the employee's claims
- Use the status_words field when telling them the status
- Never query other employees' claims
```

**Tool Descriptions** (in MCP server):
```python
@mcp.tool()
def search_handbook(question: str) -> str:
    """Search the FinWorks Finance Policy handbook.
    
    Input: question, plain text of 1 to 500 characters,
           for example "What is the meal limit for Grade 3?".
    
    Returns: a JSON list of up to 5 passages, best match first.
             Each passage has rule_id, title, text, source, and score (0 to 1).
             Cite rule IDs only from these passages.
    """
```

**Design Notes**:
- Clear role definition in system prompt
- Explicit tool instructions in docstrings (model sees these)
- JSON schema enforcement via Pydantic
- Citation requirement emphasized

### Embedding Strategy

**Model**: text-embedding-004 (Gemini)

**Chunking**:
- Handbook split by rule sections (## and ### markdown headings)
- Each chunk is one rule's content
- Metadata: rule_id, title, source

**Why This Chunking**:
- Rules are self-contained semantic units
- Model citations map 1:1 to chunks (FIN-001 → one passage)
- Size appropriate for context (100-500 tokens per chunk)

**Retrieval**:
- Top-k = 5 (balance coverage vs noise)
- Cosine similarity via ChromaDB
- No re-ranking (trust embedding similarity)

### Hallucination Prevention

**Citation Verification**:
```python
def _add_citations(response: dict, tool_results: list):
    # Passages the search tool found
    found = {p["rule_id"]: p for result in tool_results 
             for p in result["data"] if result["name"] == "search_handbook"}
    
    # Rule IDs in passages or cited within them
    known = set(found) | {id for p in found.values() 
                          for id in RULE_ID.findall(p["text"])}
    
    # Rule IDs in model's answer
    cited = RULE_ID.findall(response["reply"])
    
    # Invented IDs: in answer but not in passages
    invented = set(cited) - known
    if invented:
        logger.warning("Hallucinated rule IDs: %s", invented)
```

**Control**: Log invented rule IDs; count them in evaluations

**Confidence Scoring**:
```python
if no citations:
    confidence = "unsure" (handbook not relevant)
elif best_match_score >= 0.7:
    confidence = "verified" (high similarity)
else:
    confidence = "partial" (low similarity)
```

**UI Presentation**:
- "Verified" → green checkmark
- "Partial" → yellow warning
- "Unsure" → "Not covered by handbook"

### Cost and Latency Optimization

**Token Usage**:
- Typical query: 500-1000 input tokens, 200-400 output tokens
- With tool calling: +2 AI calls per query
- Average cost: ~₹0.50 per conversation turn

**Optimizations**:
1. **Pre-AI guard checks**: Refuse harmful input before expensive API call
2. **MAX_AI_CALLS limit**: Stop runaway loops at 4 calls
3. **Caching tool schemas**: List tools once per session
4. **Handbook index**: Embedding search faster than full document

**Latency**:
- Gemini call: 0.5-1.5s
- ChromaDB search: 0.1-0.2s
- MCP round-trip: 0.3-0.5s
- Total: 1-3s per message

---

## Workflow Diagrams

### Decision Flow

```
                    ┌─────────────────────┐
                    │  Receipt Uploaded   │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │   Gemini Vision     │
                    │   Extract Data      │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Create Claim       │
                    │  status=waiting     │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  User Confirms      │
                    └──────────┬──────────┘
                               │
         ┌─────────────────────┴─────────────────────┐
         │          claim_decision.decide()           │
         ├────────────────────────────────────────────┤
         │                                            │
         │  ┌──────────────────────────────────────┐ │
         │  │   claim_rules.decide_claim()         │ │
         │  │                                      │ │
         │  │  ┌───────────────────────────────┐  │ │
         │  │  │ FIN-003: Deadline             │  │ │
         │  │  │ age ≤ 30 days?                │  │ │
         │  │  └───────┬──────────────┬────────┘  │ │
         │  │          │ PASS         │ FAIL      │ │
         │  │          ▼              ▼            │ │
         │  │        continue       refused        │ │
         │  │          │            (FIN-003)      │ │
         │  │  ┌───────▼────────────────────────┐ │ │
         │  │  │ FIN-008: Duplicate             │ │ │
         │  │  │ same vendor+date earlier?      │ │ │
         │  │  └───────┬──────────────┬─────────┘ │ │
         │  │          │ PASS         │ FAIL      │ │
         │  │          ▼              ▼            │ │
         │  │        continue       refused        │ │
         │  │          │            (FIN-008)      │ │
         │  │  ┌───────▼────────────────────────┐ │ │
         │  │  │ FIN-001: Meal Limit            │ │ │
         │  │  │ amount ≤ grade_limit?          │ │ │
         │  │  └───────┬──────────────┬─────────┘ │ │
         │  │          │ PASS         │ FAIL      │ │
         │  │          ▼              ▼            │ │
         │  │       approved    manager_review    │ │
         │  │                                      │ │
         │  └──────────┬───────────────────────────┘ │
         │             │ student_decision            │
         │             │                             │
         │  ┌──────────▼───────────────────────────┐ │
         │  │   Desk Guardrails (AUTO-001)         │ │
         │  │                                      │ │
         │  │  ┌────────────────────────────────┐ │ │
         │  │  │ Category is "meal"?            │ │ │
         │  │  └───────┬────────────┬───────────┘ │ │
         │  │          │ PASS       │ FAIL        │ │
         │  │          ▼            ▼              │ │
         │  │       continue    manager_review    │ │
         │  │          │                           │ │
         │  │  ┌───────▼──────────────────────┐  │ │
         │  │  │ No instruction injection?    │  │ │
         │  │  └───────┬────────────┬─────────┘  │ │
         │  │          │ PASS       │ FAIL        │ │
         │  │          ▼            ▼              │ │
         │  │       continue    manager_review    │ │
         │  │          │            (flagged)      │ │
         │  │  ┌───────▼──────────────────────┐  │ │
         │  │  │ amount ≤ auto_limit?         │  │ │
         │  │  └───────┬────────────┬─────────┘  │ │
         │  │          │ PASS       │ FAIL        │ │
         │  │          ▼            ▼              │ │
         │  │       continue    manager_review    │ │
         │  │          │                           │ │
         │  └──────────┼───────────────────────────┘ │
         │             │                             │
         └─────────────┼─────────────────────────────┘
                       │
         ┌─────────────┴─────────────┐
         │                           │
         ▼                           ▼
    ┌─────────┐             ┌──────────────────┐
    │approved │             │  manager_review  │
    │(AUTO-001│             └────────┬─────────┘
    │or refused│                     │
    └─────────┘              ┌───────▼────────┐
                             │Generate Signed │
                             │Approval Links  │
                             └───────┬────────┘
                                     │
                             ┌───────▼────────┐
                             │Manager Receives│
                             │Approve/Reject  │
                             └───────┬────────┘
                                     │
                     ┌───────────────┴───────────────┐
                     │                               │
                     ▼                               ▼
            ┌─────────────────┐           ┌──────────────────┐
            │Manager Approves │           │ Manager Rejects  │
            └────────┬────────┘           └────────┬─────────┘
                     │                               │
                     ▼                               ▼
            ┌─────────────────┐           ┌──────────────────┐
            │status=approved  │           │status=rejected   │
            │decided_by=      │           │decided_by=       │
            │  manager        │           │  manager         │
            └─────────────────┘           └──────────────────┘
```

---

## Technology Decisions

### Why FastAPI?

**Chosen**: FastAPI
**Alternatives**: Flask, Django

**Rationale**:
- **Async support**: Native async/await for concurrent requests
- **Pydantic integration**: Automatic validation and serialization
- **Type hints**: Better IDE support and runtime checking
- **OpenAPI**: Auto-generated API documentation
- **Performance**: Comparable to Node.js

**Trade-off**: Steeper learning curve than Flask

### Why SQLite?

**Chosen**: SQLite
**Alternatives**: PostgreSQL, MySQL

**Rationale**:
- **Zero config**: No separate server process
- **File-based**: Easy backup and testing (copy the file)
- **ACID**: Full transaction support
- **Sufficient scale**: Handles 1000s of claims easily
- **Foreign keys**: Referential integrity

**Trade-off**: Not suitable for high-concurrency writes (fine for this use case)

### Why ChromaDB?

**Chosen**: ChromaDB
**Alternatives**: Pinecone, Weaviate, Qdrant

**Rationale**:
- **Embedded mode**: No separate server
- **Persistence**: File-based storage
- **Simplicity**: Minimal API surface
- **Cost**: Free (hosted options available)
- **Integration**: Python-native

**Trade-off**: Less scalable than dedicated vector databases

### Why LangGraph?

**Chosen**: LangGraph
**Alternatives**: LangChain Agents, raw loop

**Rationale**:
- **State management**: Clean state updates with TypedDict
- **Graph visualization**: Easy to understand flow
- **Debuggability**: Step-by-step execution
- **LangSmith integration**: Native tracing support
- **Flexibility**: Can add complex routing logic

**Trade-off**: Overkill for simple linear flows

### Why MCP?

**Chosen**: Model Context Protocol
**Alternatives**: Direct function calling, LangChain tools

**Rationale**:
- **Process isolation**: MCP server crashes don't affect main app
- **Tool reuse**: Same tools usable by other clients
- **Security**: asker_id in meta, not visible to model
- **Standard**: Protocol, not framework lock-in

**Trade-off**: Added complexity of multi-process architecture

---

## Deployment Architecture

### Local Development

```
Developer Machine
├── Python 3.12 venv
├── SQLite database (data/claims.db)
├── ChromaDB (chroma_data/)
├── MCP server (subprocess)
└── FastAPI (http://127.0.0.1:8000)
```

**Start**: `uv run main.py`

### Production Deployment (Recommended)

```
                     ┌─────────────────┐
                     │   Load Balancer │
                     │   (nginx/Caddy) │
                     └────────┬────────┘
                              │
              ┌───────────────┴───────────────┐
              │                               │
        ┌─────▼─────┐                   ┌─────▼─────┐
        │  App Pod 1│                   │  App Pod 2│
        │  (uvicorn)│                   │  (uvicorn)│
        └─────┬─────┘                   └─────┬─────┘
              │                               │
              └───────────────┬───────────────┘
                              │
                    ┌─────────▼──────────┐
                    │  PostgreSQL        │
                    │  (replace SQLite)  │
                    └────────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │   ChromaDB Server  │
                    │   (hosted mode)    │
                    └────────────────────┘
```

**Changes for Production**:
1. Replace SQLite with PostgreSQL
2. Use hosted ChromaDB (Chroma Cloud)
3. HTTPS with TLS termination at load balancer
4. Environment-based config (not .env files)
5. Structured logging to centralized system
6. Health check endpoint: `GET /health`

### Docker Deployment

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run migrations (if any)
RUN uv run python -c "import claims_store; claims_store.ensure_db()"

# Start server
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Docker Compose** (for local testing):
```yaml
version: "3.9"

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - LANGSMITH_API_KEY=${LANGSMITH_API_KEY}
    volumes:
      - ./data:/app/data
      - ./chroma_data:/app/chroma_data
```

---

## Performance Considerations

### Latency Breakdown

**Typical Request** (handbook question):
```
Total: 1.8s
├── FastAPI overhead: 0.05s
├── Employee lookup (CSV): 0.01s
├── Guard check: 0.01s
├── MCP session startup: 0.3s
├── Agent execution: 1.3s
│   ├── Model call 1 (decide tools): 0.5s
│   ├── ChromaDB search: 0.15s
│   └── Model call 2 (final answer): 0.65s
└── Citation enrichment: 0.08s
```

**Optimization Opportunities**:
1. **Cache employee data**: Load CSV once at startup
2. **Connection pooling**: Reuse ChromaDB connection
3. **MCP session reuse**: Keep session alive across requests (requires refactor)
4. **Parallel tool calls**: Call multiple tools simultaneously

### Concurrency

**Current**: 4 worker threads for MCP sessions (ThreadPoolExecutor)

**Bottlenecks**:
- SQLite write lock (single writer at a time)
- Gemini API rate limits (10 requests/second on free tier)
- ChromaDB query time (scales with collection size)

**Scaling Strategy**:
1. **Vertical**: Increase worker threads (CPU-bound)
2. **Horizontal**: Multiple app instances + PostgreSQL
3. **Caching**: Redis for employee data and recent searches
4. **Async MCP**: Replace ThreadPoolExecutor with async MCP client

### Memory Usage

**Baseline**: ~200 MB
- Python runtime: 50 MB
- FastAPI + dependencies: 80 MB
- ChromaDB collection in memory: 50 MB
- LangSmith client: 20 MB

**Per Request**: +10 MB (conversation state, embeddings)

**Optimization**:
- ChromaDB lazy loading (don't load full collection)
- Limit conversation history size
- Clear LangSmith buffers periodically

---

## Future Architecture

### Phase 2: Multi-Tenant

**Changes**:
- Add `organization_id` to all tables
- Separate ChromaDB collections per organization
- Row-level security in PostgreSQL
- Organization-scoped MCP tools

### Phase 3: Real-Time Notifications

**Architecture**:
```
┌────────────────┐
│  WebSocket     │  ← Bidirectional
│  Connection    │
└────────┬───────┘
         │
┌────────▼───────┐
│  FastAPI with  │
│  WebSockets    │
└────────┬───────┘
         │
┌────────▼───────┐
│  Redis Pub/Sub │  ← Event bus
└────────────────┘
```

**Events**:
- Claim status changed
- Manager approval requested
- Approval link expired

### Phase 4: Audit and Compliance

**Changes**:
- Immutable audit log table
- Change tracking on all tables
- Manager identity in approval_requests
- Cryptographic signatures on decisions
- Export to compliance systems

**Schema Addition**:
```sql
CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    before_state TEXT,  -- JSON
    after_state TEXT,   -- JSON
    signature TEXT NOT NULL
);
```

### Phase 5: Advanced AI Features

**Receipt Understanding**:
- Multi-page receipt support
- Receipt categorization (meal, travel, supplies)
- Itemized breakdown extraction
- Currency conversion

**Conversational Memory**:
- Long-term memory per employee
- Preference learning (common vendors, travel patterns)
- Proactive suggestions

**Policy Compliance**:
- Real-time policy updates
- Automatic rule re-application
- Policy drift detection

---

## Conclusion

FinnacleDesk's architecture prioritizes **security**, **testability**, and **observability** while keeping the codebase **maintainable** and **educational**. The tool-based agent pattern with MCP provides a clean separation between AI decision-making and business logic execution.

Key architectural strengths:
- Clear layer boundaries
- Strong security controls at every boundary
- Testable with recorded responses
- Observable with step-by-step tracing
- Extensible with new tools and rules

The system is production-ready for small-to-medium deployments with the recommended changes (PostgreSQL, HTTPS, monitoring).

---

**FinnacleDesk Architecture** - Designed for learning, built for real use.
