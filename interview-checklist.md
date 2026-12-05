# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. each components have different responsiblities.this makes the system easier to test and debug. the chat page takes the question and sends it to server and the server passes it to handle() function which processes the request.The AI agent decides which tool is needed, such as searching the handbook or retrieving claims. answer is displayed on chat page
2.When an employee asks a question we first search the company handbook using chromadb. The relevant rules are provided to Gemini, and Gemini generates an answer.every rule has a unique id, such as FIN-001.If gemini invents a rule ID, it is removed from the verified citations.

3.The agent has limited permissions controlled by Python code.it cannot access other employees claims, accepts only authorized requests and can make a maximum of four calls. claim decisions are made using fixed rules and the agent cannot bypass the managers approval. This ensures that the ai works safely within its limits.
4.If the Gemini API fails, our system automatically retries. It makes a maximum of three attempts, waiting one second and then two seconds between them. If all three attempts fail, it displays a friendly error message instead of crashing
5.We only send the user's question and the relevant information needed to answer it. We use made-up employee data to protect privacy. API keys are stored securely in the .env file and are not sent to the model. The employee's identity is determined by the system, not by what they type in the chat.
6.We use exponential backoff for API retries, vector similarity to find relevant handbook rules, and sets to verify rule IDs and detect duplicates. We use graphs to control the agent's flow, pattern matching for security, decision tables for claim decisions, and a state machine for approvals. Hash-based signatures and conditional updates prevent tampering and repeated approvals.
7.Token count and response time are displayed below each reply. LangSmith tracks the actual cost. Module 3b requires two or three AI calls for tool selection, execution and final response, which increases cost and response time. The evaluation report shows the overall cost and latency.
8.We built the project module by module using Kiro, verified its suggestions, implemented the requirements and tested each module. Git tags track our progress, and guide-history stores our discussions with Kiro. One recommendation we rejected was returning an empty list when the index was not built. Instead, we chose to display a clear error.
