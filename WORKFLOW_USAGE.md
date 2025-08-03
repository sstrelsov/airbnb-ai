# String Viability Calculator Workflow

A conversational workflow built with LangGraph that calculates string viability by processing numbers through tools.

## 🚀 Features

- **Conversational Interface**: Chat-based interaction that prompts for numbers
- **Tool Integration**: Uses `calculate_str_viability` tool to process numbers (multiplies by 2)
- **Conditional Edges**: LLM decides when to use tools based on conversation context
- **Memory**: Maintains conversation history across interactions
- **Continuous Operation**: Keeps running until you say 'quit'
- **Modular Design**: Tools separated in their own file for clean code organization

## 📁 Project Structure

```
src/
  agent/
    graph.py      # Main workflow implementation
    tools.py      # Tool definitions (calculate_str_viability)
test_workflow.py  # Test suite for functionality
```

## 🛠️ Setup

1. **Install Dependencies** (already done):
   ```bash
   pip install langchain-anthropic langchain-openai
   ```

2. **Set API Key**:
   ```bash
   # For Anthropic Claude (recommended)
   export ANTHROPIC_API_KEY="your_anthropic_key_here"
   
   # OR for OpenAI (fallback)
   export OPENAI_API_KEY="your_openai_key_here"
   ```

## 🎯 Usage

### Run the Workflow
```bash
python src/agent/graph.py
```

### Example Conversation
```
You: Hello!
Assistant: Hi! I'm here to help you calculate string viability. Please give me a number and I'll process it for you.

You: 5
Assistant: I'll calculate the string viability for 5.
[Uses calculate_str_viability tool]
The string viability for 5 is 10.0! Would you like to calculate another number?

You: What about 7.5?
Assistant: Let me calculate that for you.
[Uses calculate_str_viability tool]
The string viability for 7.5 is 15.0! Anything else you'd like to calculate?

You: quit
Assistant: Goodbye! Thanks for using the String Viability Calculator!
```

### Run Tests
```bash
python test_workflow.py
```

## 🔧 How It Works

### Architecture
- **StateGraph**: Manages conversation flow and memory
- **Conditional Edges**: LLM decides whether to use tools based on context
- **Memory**: InMemorySaver provides conversation persistence
- **Tool Binding**: LLM has access to `calculate_str_viability` tool

### Flow
1. User provides input
2. LLM analyzes input and conversation history
3. If a number is detected → calls `calculate_str_viability` tool
4. Tool processes number (multiplies by 2) and returns result
5. LLM provides friendly response with result
6. Loop continues until user says 'quit'

### Memory
- Uses LangGraph's checkpointing system
- Conversation state persists across interactions
- Thread-based memory management

## 🔨 Customization

### Adding New Tools
1. Add tool function to `src/agent/tools.py`:
   ```python
   @tool
   def my_new_tool(input_param: str) -> str:
       """Tool description."""
       return f"Processed: {input_param}"
   ```

2. Add to `AVAILABLE_TOOLS` list:
   ```python
   AVAILABLE_TOOLS = [calculate_str_viability, my_new_tool]
   ```

### Modifying the Workflow
- Edit `chatbot_node()` in `graph.py` to change LLM behavior
- Modify `should_use_tools()` for different tool routing logic
- Update system prompt to guide conversation differently

## 🧪 TypeScript Developer Notes

Coming from TypeScript, here are Python equivalents:

| TypeScript | Python | Purpose |
|------------|---------|---------|
| `interface` | `TypedDict` | Type definitions |
| JSDoc `/** */` | Docstrings `""" """` | Documentation |
| `type` unions | `Union[Type1, Type2]` | Union types |
| `@decorator` | `@decorator` | Same syntax! |
| Arrow functions | Lambda or def | Function definitions |

### Type Hints (Python's TypeScript)
```python
# TypeScript: function calculate(num: number): number
def calculate(num: Union[int, float]) -> float:
    return num * 2

# TypeScript: interface State { messages: Message[] }
class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
```

## 🎉 Ready to Use!

Your workflow is now ready! It provides:
- ✅ Modular tool architecture
- ✅ Conversational interface with memory
- ✅ Conditional tool usage
- ✅ Continuous operation until 'quit'
- ✅ Comprehensive documentation
- ✅ Test coverage

Happy coding! 🚀