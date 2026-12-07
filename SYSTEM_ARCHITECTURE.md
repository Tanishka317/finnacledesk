# FinnacleDesk System Architecture

**Visual system architecture diagrams using Mermaid**

---

## High-Level System Architecture

```mermaid
graph TB
    subgraph Client["Client Layer"]
        WebUI["Web UI<br/>(React SPA)"]
        CLI["ask.py CLI"]
        ManagerUI["Manager UI"]
    end

    subgraph API["API Layer"]
        FastAPI["FastAPI Application<br/>(main.py)"]
        ChatEndpoint["/api/chat"]
        EmployeesEndpoint["/api/employees"]
        ApproveEndpoint["/approve"]
    end

    subgraph Business["Business Logic Layer"]
        Handler["handler.py<br/>(Message Router)"]
        Guard["guard.py<br/>(Security Checks)"]
        ReceiptFlow["receipt_flow.py<br/>(Receipt Workflow)"]
        Agent["agent.py<br/>(LangGraph Agent)"]
        Decision["claim_decision.py<br/>(Decision Engine)"]
        ClaimRules["claim_rules.py<br/>(3 Rules: FIN-001, FIN-003, FIN-008)"]
        Approvals["approvals.py<br/>(Manager Workflow)"]
        Links["links.py<br/>(Crypto & Validation)"]
    end

    subgraph MCP["MCP Integration Layer"]
        MCPRuntime["mcp_runtime.py<br/>(Session Manager)"]
        MCPServer["finnacle_mcp_server<br/>(Separate Process)"]
        SearchTool["search_handbook()"]
        ClaimsTool["get_my_expense_claims()"]
    end

    subgraph Data["Data & Storage Layer"]
        SQLite["SQLite Database<br/>(claims.db)"]
        ChromaDB["ChromaDB<br/>(Vector Store)"]
        CSV["CSV Files<br/>(employees, rules)"]
        Handbook["finance-policy.md"]
    end

    subgraph External["External Services"]
        Gemini["Google Gemini API<br/>(Text, Vision, Embeddings)"]
        LangSmith["LangSmith<br/>(Tracing)"]
    end

    WebUI --> FastAPI
    CLI --> FastAPI
    ManagerUI --> FastAPI
    
    FastAPI --> ChatEndpoint
    FastAPI --> EmployeesEndpoint
    FastAPI --> ApproveEndpoint
    
    ChatEndpoint --> Handler
    ApproveEndpoint --> Approvals
    
    Handler --> Guard
    Handler --> ReceiptFlow
    Handler --> Agent
    
    ReceiptFlow --> Decision
    Decision --> ClaimRules
    Decision --> Approvals
    
    Agent --> MCPRuntime
    MCPRuntime --> MCPServer
    MCPServer --> SearchTool
    MCPServer --> ClaimsTool
    
    Approvals --> Links
    
    Handler --> SQLite
    ReceiptFlow --> SQLite
    Decision --> SQLite
    Approvals --> SQLite
    
    SearchTool --> ChromaDB
    ClaimsTool --> SQLite
    
    ChromaDB --> Handbook
    Handler --> CSV
    Decision --> CSV
    
    Agent --> Gemini
    ReceiptFlow --> Gemini
    SearchTool --> Gemini
    
    Handler --> LangSmith
    Agent --> LangSmith

    style Client fill:#e3f2fd
    style API fill:#fff3e0
    style Business fill:#f3e5f5
    style MCP fill:#e8f5e9
    style Data fill:#fce4ec
    style External fill:#fff9c4
```

---

## Detailed Component Architecture

```mermaid
graph TB
    subgraph Presentation["Presentation Layer"]
        UI1["React SPA"]
        UI2["CLI Tool"]
        UI3["Manager Portal"]
    end

    subgraph Gateway["API Gateway Layer"]
        Main["main.py<br/>FastAPI App"]
        ApprovalPages["approval_pages.py<br/>Manager Routes"]
    end

    subgraph Orchestration["Orchestration Layer"]
        Handler["handler.py"]
        Guard["guard.py"]
        ReceiptFlow["receipt_flow.py"]
    end

    subgraph AgentLayer["Agent Layer"]
        LangGraph["agent.py<br/>LangGraph StateGraph"]
        ModelStep["Model Step<br/>(Gemini decides tools)"]
        ToolStep["Tool Step<br/>(Execute tools)"]
        Route["Routing Logic<br/>(tool_calls < MAX_AI_CALLS)"]
    end

    subgraph DecisionLayer["Decision Layer"]
        ClaimDecision["claim_decision.py"]
        StudentRules["claim_rules.py<br/>FIN-001, FIN-003, FIN-008"]
        DeskGuardrails["Desk Guardrails<br/>AUTO-001"]
        ManagerApproval["approvals.py"]
        CryptoLinks["links.py<br/>HMAC-SHA256"]
    end

    subgraph Integration["Integration Layer"]
        MCPRuntime["mcp_runtime.py<br/>Per-message sessions"]
        MCPServer["finnacle_mcp_server"]
        ModelTools["model_tools.py<br/>Tool helpers"]
    end

    subgraph DataAccess["Data Access Layer"]
        ClaimsStore["claims_store.py<br/>SQLite operations"]
        HandbookSearch["handbook_search.py<br/>Vector search"]
        ReceiptReader["receipt_reader.py<br/>OCR + injection detection"]
    end

    subgraph Storage["Storage"]
        DB["SQLite<br/>claims.db"]
        Vector["ChromaDB<br/>chroma_data/"]
        Files["CSV & Markdown"]
    end

    subgraph Services["External Services"]
        GeminiAPI["Gemini API"]
        LangSmithAPI["LangSmith"]
    end

    UI1 --> Main
    UI2 --> Main
    UI3 --> ApprovalPages
    
    Main --> Handler
    ApprovalPages --> ManagerApproval
    
    Handler --> Guard
    Handler --> ReceiptFlow
    Handler --> LangGraph
    
    LangGraph --> ModelStep
    ModelStep --> ToolStep
    ToolStep --> Route
    Route --> ModelStep
    Route --> Handler
    
    ReceiptFlow --> ClaimDecision
    ClaimDecision --> StudentRules
    ClaimDecision --> DeskGuardrails
    ClaimDecision --> ManagerApproval
    
    ManagerApproval --> CryptoLinks
    
    LangGraph --> MCPRuntime
    MCPRuntime --> MCPServer
    MCPServer --> ModelTools
    
    MCPServer --> ClaimsStore
    MCPServer --> HandbookSearch
    ReceiptFlow --> ReceiptReader
    
    ClaimsStore --> DB
    HandbookSearch --> Vector
    Handler --> Files
    ClaimDecision --> Files
    
    ModelStep --> GeminiAPI
    ReceiptReader --> GeminiAPI
    HandbookSearch --> GeminiAPI
    
    Handler --> LangSmithAPI
    LangGraph --> LangSmithAPI

    style Presentation fill:#e3f2fd
    style Gateway fill:#fff3e0
    style Orchestration fill:#f3e5f5
    style AgentLayer fill:#e8f5e9
    style DecisionLayer fill:#ffe0b2
    style Integration fill:#c8e6c9
    style DataAccess fill:#ffccbc
    style Storage fill:#fce4ec
    style Services fill:#fff9c4
```

---

## Chat Message Data Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Web UI
    participant API as FastAPI
    participant Handler as handler.py
    participant Guard as guard.py
    participant Agent as agent.py<br/>(LangGraph)
    participant MCP as MCP Server
    participant Search as handbook_search
    participant ChromaDB as ChromaDB
    participant Gemini as Gemini API
    participant LS as LangSmith

    User->>UI: "What is my meal limit?"
    UI->>API: POST /api/chat<br/>{message, employee_id: "E012"}
    
    API->>Handler: handle(message, asker)
    Handler->>Handler: Verify employee in CSV
    
    Handler->>Guard: refusal_for(text)
    Guard-->>Handler: None (allowed)
    
    Handler->>Agent: answer(text, asker_id)
    activate Agent
    
    Note over Agent: LangGraph StateGraph
    Agent->>Agent: Model Step 1
    Agent->>Gemini: Call with tools available
    Gemini-->>Agent: "Call search_handbook"
    
    Agent->>Agent: Tool Step
    Agent->>MCP: call_tool("search_handbook", {question})
    MCP->>Search: search(question)
    Search->>ChromaDB: query(embedding)
    ChromaDB-->>Search: 5 passages
    Search-->>MCP: JSON passages
    MCP-->>Agent: Tool result
    
    Agent->>Agent: Model Step 2
    Agent->>Gemini: Generate answer with passages
    Gemini-->>Agent: Final reply (cites FIN-001)
    
    deactivate Agent
    Agent-->>Handler: {reply, steps, tool_results, usage}
    
    Handler->>Handler: _add_citations()<br/>Extract rule IDs
    Handler->>Handler: Check hallucinations
    
    Handler-->>API: {reply, steps, citations, confidence}
    API-->>UI: JSON response
    UI->>User: Display answer with citations
    
    Handler->>LS: Trace data
```

---

## Receipt Upload and Decision Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Web UI
    participant API as FastAPI
    participant Handler as handler.py
    participant Flow as receipt_flow.py
    participant Reader as receipt_reader.py
    participant Gemini as Gemini Vision
    participant Store as claims_store.py
    participant DB as SQLite
    participant Decision as claim_decision.py
    participant Rules as claim_rules.py
    participant Approvals as approvals.py

    User->>UI: Upload receipt image
    UI->>API: POST /api/chat<br/>{image, employee_id}
    
    API->>Handler: handle({image})
    Handler->>Flow: handle_image(message, employee)
    
    Flow->>Reader: read(image_data)
    Reader->>Gemini: Extract data from image
    Gemini-->>Reader: {vendor, date, amount, category, text}
    Reader->>Reader: Detect injection phrases
    Reader-->>Flow: Structured data
    
    Flow->>Store: create_claim(employee_id, data)
    Store->>DB: INSERT INTO claims<br/>status='waiting_confirm'
    DB-->>Store: claim_id: EXP-0042
    Store-->>Flow: claim
    
    Flow-->>Handler: Show extracted data
    Handler-->>UI: {choices: ["Looks good", "Correct", "Cancel"]}
    
    User->>UI: "Looks good"
    UI->>API: POST /api/chat {message: "Looks good"}
    
    API->>Handler: handle(message)
    Handler->>Flow: handle_waiting(text, employee)
    
    Flow->>Decision: decide(claim)
    
    Note over Decision: Load rules from CSV
    Decision->>Rules: decide_claim(claim, rules, earlier)
    
    Note over Rules: Check FIN-003 (deadline)
    Rules->>Rules: age ≤ 30 days? PASS
    
    Note over Rules: Check FIN-008 (duplicate)
    Rules->>Rules: Same vendor+date? PASS
    
    Note over Rules: Check FIN-001 (meal limit)
    Rules->>Rules: amount ≤ grade_limit? PASS
    
    Rules-->>Decision: {decision: "approved", checks}
    
    Note over Decision: Apply AUTO-001 guardrails
    Decision->>Decision: Category is "meal"? PASS
    Decision->>Decision: No instructions? PASS
    Decision->>Decision: amount ≤ auto_limit? PASS
    
    alt All checks pass
        Decision-->>Flow: {decision: "approved", decided_by: "AUTO-001"}
        Flow->>Store: update_claim(status='approved')
        Store->>DB: UPDATE claims<br/>INSERT checks
        Flow-->>Handler: Success message
    else Over auto_limit or failed check
        Decision-->>Flow: {decision: "manager_review"}
        Flow->>Store: update_claim(status='manager_review')
        Flow->>Approvals: request_approval(claim)
        Approvals->>Approvals: Generate HMAC tokens
        Approvals->>DB: INSERT approval_requests
        Approvals-->>Flow: {approve_link, reject_link}
        Flow-->>Handler: "Sent for manager approval"
    end
    
    Handler-->>UI: Response
    UI->>User: Display result
```

---

## Manager Approval Workflow

```mermaid
sequenceDiagram
    actor Manager
    participant Email as Email/Notification
    participant Browser as Web Browser
    participant API as approval_pages.py
    participant Approvals as approvals.py
    participant Links as links.py
    participant DB as SQLite

    Note over Email: Manager receives<br/>approval request
    Email->>Email: approve_link:<br/>EXP-0043.approve.expiry.signature
    
    Manager->>Browser: Click approve link
    Browser->>API: GET /approve?t=token
    
    API->>Approvals: view_for_token(token)
    Approvals->>Links: check_token(token)
    
    Links->>Links: Parse token parts
    Links->>Links: Recompute HMAC signature
    Links->>Links: Compare signatures (constant-time)
    
    alt Invalid signature
        Links-->>Approvals: outcome: "invalid"
        Approvals-->>API: {outcome: "invalid"}
        API-->>Browser: "Invalid link"
    else Expired
        Links-->>Approvals: outcome: "expired"
        Approvals-->>API: {outcome: "expired"}
        API-->>Browser: "Link expired"
    else Valid
        Links-->>Approvals: outcome: "ok"
        Approvals->>DB: SELECT claim WHERE claim_id
        DB-->>Approvals: Claim details
        Approvals-->>API: {claim, waiting: true}
        API-->>Browser: Render confirmation page
    end
    
    Manager->>Browser: Click "Confirm"
    Browser->>API: POST /approve/decide {token}
    
    API->>Approvals: decide(token)
    Approvals->>Links: check_token(token)
    Links-->>Approvals: outcome: "ok"
    
    Approvals->>DB: BEGIN IMMEDIATE
    
    Note over DB: Exclusive lock acquired
    
    Approvals->>DB: UPDATE claims<br/>SET status='approved', decided_by='manager'<br/>WHERE claim_id=? AND status='manager_review'
    
    alt First click (1 row updated)
        DB-->>Approvals: rowcount=1
        Approvals->>DB: UPDATE approval_requests<br/>SET decision='approve', decided_at=now
        Approvals->>DB: COMMIT
        Approvals-->>API: {outcome: "recorded"}
        API-->>Browser: Redirect to success page
        Browser->>Manager: "Decision recorded: approved"
    else Already decided (0 rows)
        DB-->>Approvals: rowcount=0
        Approvals->>DB: ROLLBACK
        Approvals->>DB: SELECT status FROM claims
        DB-->>Approvals: status: "approved"
        Approvals-->>API: {outcome: "already", status: "approved"}
        API-->>Browser: "Already approved"
    end
```

---

## LangGraph Agent State Machine

```mermaid
stateDiagram-v2
    [*] --> ModelStep1: User message
    
    state ModelStep1 {
        [*] --> CallGemini: messages + tools
        CallGemini --> ParseResponse: Response
        ParseResponse --> CheckToolCalls: Extract tool_calls
    }
    
    ModelStep1 --> RouteDecision: tool_calls, ai_calls
    
    state RouteDecision <<choice>>
    RouteDecision --> ToolStep: tool_calls present<br/>AND ai_calls < MAX_AI_CALLS
    RouteDecision --> End: No tool_calls<br/>OR ai_calls ≥ MAX_AI_CALLS
    
    state ToolStep {
        [*] --> ExecuteTools: For each tool_call
        ExecuteTools --> CallMCP: call_tool(name, args)
        CallMCP --> RecordResult: data or error
        RecordResult --> NextTool: More tools?
        NextTool --> ExecuteTools: Yes
        NextTool --> FormatReply: No
        FormatReply --> [*]: tool_reply message
    }
    
    ToolStep --> ModelStep2: Add tool results to messages
    
    state ModelStep2 {
        [*] --> CallGemini2: messages + tool results
        CallGemini2 --> ParseResponse2: Response
        ParseResponse2 --> [*]: Extract reply
    }
    
    ModelStep2 --> RouteDecision: Increment ai_calls
    
    End --> [*]: Return {reply, steps, usage}
    
    note right of RouteDecision
        MAX_AI_CALLS = 4
        Prevents infinite loops
    end note
    
    note right of ToolStep
        Tools executed in sequence
        Errors returned to model
    end note
```

---

## Security Architecture

```mermaid
graph TB
    subgraph Inputs["Input Sources"]
        UserText["User Text Input"]
        ReceiptImage["Receipt Image"]
        ApprovalLink["Approval Link"]
    end

    subgraph Guards["Security Guards"]
        InputVal["Input Validation<br/>(Pydantic)"]
        GuardCheck["guard.py<br/>(Pattern matching)"]
        InjectionDetect["Injection Detection<br/>(Receipt text)"]
        TokenValidation["Token Validation<br/>(HMAC signature)"]
    end

    subgraph Authorization["Authorization"]
        EmployeeVerify["Employee Verification<br/>(CSV lookup)"]
        AskerIDMeta["asker_id in MCP meta<br/>(not from model)"]
        ClaimOwnership["Claim Ownership<br/>(employee_id match)"]
    end

    subgraph Crypto["Cryptography"]
        KeyGen["Key Generation<br/>(32 random bytes)"]
        KeyStorage["Key Storage<br/>(0600 permissions)"]
        HMAC["HMAC-SHA256<br/>(signature)"]
        ConstantTime["Constant-time Compare"]
    end

    subgraph DataProtection["Data Protection"]
        Transactions["ACID Transactions<br/>(SQLite)"]
        ForeignKeys["Foreign Key Constraints"]
        OnceOnly["Once-only Approval<br/>(Guarded UPDATE)"]
    end

    subgraph Guardrails["Decision Guardrails"]
        CategoryCheck["Category Validation<br/>(meal only)"]
        AmountLimit["Amount Limit<br/>(AUTO-001)"]
        InstructionFlag["Instruction Flagging<br/>(routes to manager)"]
    end

    UserText --> InputVal
    UserText --> GuardCheck
    ReceiptImage --> InputVal
    ReceiptImage --> InjectionDetect
    ApprovalLink --> TokenValidation

    InputVal --> EmployeeVerify
    GuardCheck --> EmployeeVerify
    
    EmployeeVerify --> AskerIDMeta
    AskerIDMeta --> ClaimOwnership
    
    TokenValidation --> HMAC
    HMAC --> KeyStorage
    KeyGen --> KeyStorage
    HMAC --> ConstantTime
    
    InjectionDetect --> InstructionFlag
    InstructionFlag --> Guardrails
    
    CategoryCheck --> Guardrails
    AmountLimit --> Guardrails
    
    ClaimOwnership --> Transactions
    OnceOnly --> Transactions
    Transactions --> ForeignKeys

    style Inputs fill:#ffebee
    style Guards fill:#e3f2fd
    style Authorization fill:#f3e5f5
    style Crypto fill:#e8f5e9
    style DataProtection fill:#fff3e0
    style Guardrails fill:#fce4ec
```

---

## Database Schema

```mermaid
erDiagram
    CLAIMS ||--o{ CHECKS : has
    CLAIMS ||--o| APPROVAL_REQUESTS : requires
    
    CLAIMS {
        string claim_id PK
        string employee_id
        string expense_date
        string vendor
        string category
        real amount
        string status
        string decided_by
        string submitted_on
        string printed_text
        string instructions_found
    }
    
    CHECKS {
        int id PK
        string claim_id FK
        string rule_id
        string name
        string checked
        boolean passed
    }
    
    APPROVAL_REQUESTS {
        string claim_id PK_FK
        string issued_at
        int expires_at
        string decision
        string decided_at
    }
    
    CLAIMS }o--|| EMPLOYEES : submitted_by
    
    EMPLOYEES {
        string employee_id PK
        string name
        string title
        string department
        string location
        string grade
    }
```

---

## CI/CD and Evaluation Flow

```mermaid
graph LR
    subgraph Dev["Development"]
        Code["Write Code"]
        LocalTest["Run Tests<br/>uv run pytest"]
        Record["MODEL_MODE=record<br/>Save Gemini responses"]
    end

    subgraph Git["Git Operations"]
        Commit["git commit"]
        Push["git push"]
    end

    subgraph GitHub["GitHub Actions"]
        Trigger["Workflow Triggered<br/>.github/workflows/evals.yml"]
        Setup["Setup Python 3.12<br/>Install uv"]
        InstallDeps["uv sync"]
        UnitTests["pytest tests/"]
        Evals["MODEL_MODE=replay<br/>pytest evals/"]
        Report["Generate Report<br/>Pass rate, hallucinations, cost"]
    end

    subgraph Results["Results"]
        Pass["✓ All Checks Pass"]
        Fail["✗ Tests Failed"]
    end

    Code --> LocalTest
    LocalTest --> Record
    Record --> Commit
    Commit --> Push
    
    Push --> Trigger
    Trigger --> Setup
    Setup --> InstallDeps
    InstallDeps --> UnitTests
    
    UnitTests --> |Pass| Evals
    UnitTests --> |Fail| Fail
    
    Evals --> |All Pass| Pass
    Evals --> |Any Fail| Report
    Report --> Fail
    
    Pass --> |Merge PR| Code
    Fail --> |Fix Issues| Code

    style Dev fill:#e3f2fd
    style Git fill:#fff3e0
    style GitHub fill:#f3e5f5
    style Results fill:#e8f5e9
```

---

## Module Progression

```mermaid
timeline
    title FinnacleDesk Development Modules
    
    Module 1: Foundation
        : FastAPI web server
        : Employee verification
        : Gemini integration
        : React UI
        : LangSmith tracing
    
    Module 2: Handbook Search
        : ChromaDB setup
        : Semantic search
        : Citation verification
        : Confidence scoring
        : Hallucination detection
    
    Module 3a: MCP Tools
        : FastMCP server
        : search_handbook tool
        : get_my_expense_claims tool
        : MCP runtime
    
    Module 3b: LangGraph Agent
        : StateGraph implementation
        : Model step
        : Tool step
        : Routing logic
        : Step logging
    
    Module 4: Claims & Receipts
        : SQLite schema
        : Receipt OCR
        : Claim workflow
        : Three-rule system
        : Desk guardrails
        : Duplicate detection
    
    Module 5: Manager Approvals
        : HMAC-SHA256 links
        : Key management
        : Transaction safety
        : Web approval UI
        : Status tracking
    
    Module 6: Evals & CI
        : Scenario definitions
        : Recorded responses
        : Evaluation metrics
        : GitHub Actions
        : Replay mode
```

---

## Technology Stack Overview

```mermaid
mindmap
    root((FinnacleDesk))
        Backend
            Python 3.12+
            FastAPI
            Uvicorn
            Pydantic
        AI & ML
            Google Gemini 2.0 Flash
            LangGraph
            ChromaDB
            LangSmith
        MCP
            FastMCP
            Tool Architecture
            Session Management
        Data Storage
            SQLite
            CSV Files
            Vector Database
        Frontend
            React
            Vite
            SPA
        Testing
            pytest
            GitHub Actions
            Model Replay
        Security
            HMAC-SHA256
            Input Validation
            Injection Detection
            Authorization
```

---

**FinnacleDesk System Architecture** - Visualized for clarity, designed for learning.
