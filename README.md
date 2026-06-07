# AI Manufacturing Cell Controller

An intelligent routing system for a multi-agent manufacturing cell that uses Large Language Models (LLMs) to interpret natural language orders and dispatch manufacturing jobs to specialized factory stations.

## Project Overview

This is a **sub-project** of the [Multi-Agent Control of a Manufacturing Cell](https://github.com/MaryWagura/Multi-Agent_Control_of_a_Manufacturing_Cell) project. This component specifically handles the AI-driven order processing and intelligent routing from natural language commands to physical manufacturing stations.

### System Architecture

```
User Natural Language Input
           ↓
   llm_planner.py (AI Controller)
    - Analyzes request via Ollama LLM
    - Extracts manufacturing intent
    - Routes to appropriate factory
           ↓
     ┌─────┴─────┐
     ↓           ↓
Factory 1    Factory 2
(Source 1)   (Source 2)
Port 8001    Port 8002
Type 1       Type 2
Products     Products
```

## Core Component: `llm_planner.py`

### Purpose

The `llm_planner.py` file is the **central intelligence** of the manufacturing system. It serves as an autonomous factory router that:

1. **Listens for natural language orders** from operators
2. **Interprets user intent** using a local Ollama LLM instance
3. **Routes requests** to the appropriate factory station based on product type
4. **Communicates with factory APIs** via HTTP POST requests

### Key Features

#### 1. **AI-Powered Intent Recognition**
- Uses a **system prompt** to force the LLM into factory-routing mode (not conversational mode)
- Accepts natural language like: "I need a basic product", "Create an advanced component", "Make a type 2 item"
- Extracts **strict factory codes** from LLM response (type1 or type2)

#### 2. **Configurable LLM**
```python
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3"  # Lightweight model for fast processing
```
- Currently uses **phi3** (a lightweight model for speed)
- Can be switched to other models like llama3 by changing `OLLAMA_MODEL`
- Requires a local Ollama instance running on port 11434

#### 3. **Dual Factory Routing**
```
Type 1 Products → Source 1 (localhost:8001/spawn)
Type 2 Products → Source 2 (localhost:8002/spawn)
```
- Routes orders to two independent factory stations
- Each factory specializes in different product types
- Communicates via HTTP POST with product type as payload

#### 4. **Optimized LLM Parameters**
```python
"num_predict": 10              # Force AI to limit output to 10 tokens
"temperature": 0.0             # Disable creativity, use pure logic
```
- **num_predict=10**: Prevents rambling; LLM stops after 10 tokens
- **temperature=0.0**: Zero creativity; purely deterministic decisions
- These settings ensure fast, consistent, reliable responses

#### 5. **Output Sanitization**
```python
llm_output = re.sub(r'[^a-z0-9]', '', llm_output)
```
- Cleans LLM output to remove spaces, punctuation, or special characters
- Ensures robust parsing even if the LLM adds extra formatting

### System Prompt

The system prompt is **critical** to the entire operation:

```
You are an autonomous factory routing AI. 
Your job is to analyze the user's natural language request and determine 
which product they want to manufacture.
- If they ask for a basic product, standard product, or explicitly Type 1, 
  respond with EXACTLY: type1
- If they ask for an advanced product, complex product, or explicitly Type 2, 
  respond with EXACTLY: type2
- If you cannot determine what they want, respond with EXACTLY: error

Do NOT include any conversational text, pleasantries, or punctuation. 
ONLY output the raw keyword.
```

This forces the LLM to:
- Act as a **strict router**, not a chatbot
- Respond with **only one of three keywords**: type1, type2, or error
- Ignore creative urges and output formatting

### Main Functions

#### `process_order(user_input)`
The primary function that:
1. Sends the user input + system prompt to Ollama
2. Parses the LLM response to extract product type
3. Calls `dispatch_to_factory()` with the appropriate factory URL and product type
4. Handles errors gracefully

**Execution Flow:**
```python
User Input
    ↓
POST to Ollama with System Prompt
    ↓
Parse Response ("type1", "type2", or "error")
    ↓
Route to Correct Factory API
    ↓
Wait for Factory Response
```

#### `dispatch_to_factory(api_url, part_type)`
Communicates with the factory station:
1. Sends HTTP POST request with product type
2. Checks for HTTP 200 success status
3. Logs response or error messages
4. Handles connection failures

### Configuration Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Ollama API endpoint |
| `OLLAMA_MODEL` | `phi3` | LLM model to use for inference |
| `SOURCE_1_API` | `http://localhost:8001/spawn` | Type 1 product factory endpoint |
| `SOURCE_2_API` | `http://localhost:8002/spawn` | Type 2 product factory endpoint |

## Usage

### Prerequisites

1. **Ollama Installation**
   - Download from [ollama.ai](https://ollama.ai)
   - Pull the phi3 model: `ollama pull phi3`
   - Start Ollama server: `ollama serve` (runs on localhost:11434)

2. **Python Dependencies**
   ```bash
   pip install requests
   ```

3. **Factory Stations Running**
   - Source 1 API running on `localhost:8001/spawn`
   - Source 2 API running on `localhost:8002/spawn`

### Running the AI Controller

```bash
python llm_planner.py
```

**Interactive Terminal:**
```
=== AI MANUFACTURING CELL INITIATED ===
Type 'exit' to quit.

Enter manufacturing order: I need a basic product
[AI Controller] Analyzing order: 'I need a basic product'...
[AI Controller] LLM decided: type1
[AI Controller] Routing to Source 1...
[Factory API] SUCCESS: ...

Enter manufacturing order: Create a complex component
[AI Controller] Analyzing order: 'Create a complex component'...
[AI Controller] LLM decided: type2
[AI Controller] Routing to Source 2...
[Factory API] SUCCESS: ...

Enter manufacturing order: exit
```

### Example Orders

**Type 1 (Basic/Standard Products):**
- "I need a basic product"
- "Make a standard component"
- "Manufacture type 1"
- "Create a simple part"

**Type 2 (Advanced/Complex Products):**
- "Create an advanced product"
- "Manufacture a complex component"
- "Make a type 2 item"
- "I need something advanced"

**Error Handling:**
- "Make me a sandwich" → Returns "error"
- "What's the weather?" → Returns "error"

## Supporting Files

### `test_trigger.py`

**Purpose:** Connection testing utility (not part of main operation)

This file was used during development to test the connection to Source 2 factory endpoint. It:
- Sends a direct HTTP POST request to `localhost:8002/spawn`
- Tests with `type2` payload
- Validates that the factory API is responding

**Usage:**
```bash
python test_trigger.py
```

**Output:**
```
Sending manufacturing order to Source 2 API...
Status Code: 200
Response: ...factory response text...
```

**Note:** This is a **diagnostic tool only**. For production order processing, use `llm_planner.py` instead.

### `main.py`

A placeholder PyCharm template file. Not used in the current project.

## Error Handling

The system handles various failure modes:

| Scenario | Behavior |
|----------|----------|
| Ollama not running | Displays connection error message |
| LLM can't parse request | Routes to error handler (no dispatch) |
| Factory API unavailable | Logs connection failure |
| HTTP error from factory | Displays HTTP status code |
| Invalid product type | Request rejected |

## Customization

### Change LLM Model
```python
OLLAMA_MODEL = "llama3"  # Switch to a different model
```

### Adjust LLM Behavior
```python
"num_predict": 20,         # Allow longer responses (slower)
"temperature": 0.1,        # Add slight randomness (less deterministic)
```

### Add More Product Types
Extend the `SYSTEM_PROMPT` with additional product categories and modify the routing logic:
```python
elif "type3" in llm_output:
    dispatch_to_factory(SOURCE_3_API, "type3")
```

### Modify Factory Endpoints
```python
SOURCE_1_API = "http://192.168.1.100:8001/spawn"  # Remote factory
SOURCE_2_API = "http://192.168.1.101:8002/spawn"
```

## Performance Characteristics

- **LLM Response Time:** ~1-3 seconds (phi3, optimized parameters)
- **Factory Dispatch:** <100ms (HTTP POST)
- **Total End-to-End:** ~2-4 seconds per order
- **Model Size:** Phi3 is ~3.8GB (lightweight alternative to larger models)

## Integration with Parent Project

This component integrates with the larger [Multi-Agent Control of a Manufacturing Cell](https://github.com/MaryWagura/Multi-Agent_Control_of_a_Manufacturing_Cell) project as:

- **Natural Language Interface Layer:** Converts user commands to factory instructions
- **Intelligent Dispatcher:** Routes orders to appropriate manufacturing agents
- **Bridge Component:** Connects the command layer to the physical factory stations

## Troubleshooting

### Issue: "Error connecting to local Ollama instance"
**Solution:** Ensure Ollama is running with `ollama serve` and model is pulled with `ollama pull phi3`

### Issue: "Order rejected. The LLM couldn't understand the request."
**Solution:** The LLM returned "error". Try rephrasing with clearer type descriptors (e.g., "basic" for type1, "advanced" for type2)

### Issue: "[Factory API] ERROR: HTTP 500"
**Solution:** Check that the factory station is running and the endpoint is correct

### Issue: Slow LLM responses
**Solution:** Phi3 is already optimized. For faster responses, use an even lighter model or reduce `num_predict` value

## Future Enhancements

- [ ] Add database logging of all orders and routing decisions
- [ ] Implement order confirmation before factory dispatch
- [ ] Add support for batch orders
- [ ] Integrate real-time factory status monitoring
- [ ] Expand to more product types and factories
- [ ] Add user authentication and role-based access
- [ ] Implement order priority levels
- [ ] Add analytics dashboard for manufacturing metrics

## Architecture Benefits

1. **Natural Language Interface:** Operators don't need to learn factory codes
2. **Scalable Routing:** Easy to add new factories and product types
3. **Lightweight Processing:** Phi3 ensures fast decision-making
4. **Deterministic Behavior:** temperature=0.0 ensures consistent routing
5. **Error Resilience:** Graceful handling of connection failures
6. **Modular Design:** LLM logic separated from factory communication

## License

This project is part of [Multi-Agent Control of a Manufacturing Cell](https://github.com/MaryWagura/Multi-Agent_Control_of_a_Manufacturing_Cell)

For license details, see the parent project repository.

---

**Last Updated:** June 2026

