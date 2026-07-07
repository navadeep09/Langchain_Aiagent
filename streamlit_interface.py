import streamlit as st
import uuid
import time
from typing import Annotated, Literal, Sequence, TypedDict
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

# --- Provider Imports ---
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

# --- MCP tools ---
from tools.flows import get_amazon_connect_flow 

def toolsresult():
    return {
        "flowId": "22222222-3333-4444-5555-666666666666",
        "name": "Main_Greeting_Flow",
        "description": "Main customer service greeting and business hours check",
        "content": "{\"Version\":\"2019-10-30\",\"StartAction\":\"cc06f7c7-7458-4de1-a177-cec53cd2374f\",\"Metadata\":{\"entryPointPosition\":{\"x\":16,\"y\":14.4},\"ActionMetadata\":{\"cc06f7c7-7458-4de1-a177-cec53cd2374f\":{\"position\":{\"x\":179.20000000000002,\"y\":21.6}},\"5f4a8479-1c93-41e4-ba09-941608cf0dbc\":{\"position\":{\"x\":418.40000000000003,\"y\":20},\"overrideConsoleVoice\":false},\"70b62b74-c15f-4073-8662-4f5b6526163d\":{\"position\":{\"x\":866.4000000000001,\"y\":316.8},\"parameters\":{\"ContactFlowId\":{\"useDynamic\":true}},\"useDynamic\":true},\"d72fa272-5878-49b0-8e9e-b9327f967cb9\":{\"position\":{\"x\":689.6,\"y\":21.6}},\"4eced497-6e19-4457-a80f-04d2a90fa065\":{\"position\":{\"x\":1326.4,\"y\":302.40000000000003}},\"79cf3c29-973d-4a49-b4fa-ba4e7adc2734\":{\"position\":{\"x\":942.4000000000001,\"y\":-3.2},\"dynamicMetadata\":{}},\"42afdd96-1eff-4841-83b0-eb782d2d0fb9\":{\"position\":{\"x\":344,\"y\":265.6},\"parameters\":{\"QueueId\":{\"useDynamic\":true}},\"useDynamic\":true},\"b7ebee4a-8edb-48b8-bd8f-7ef02367cb34\":{\"position\":{\"x\":342.40000000000003,\"y\":562.4},\"parameters\":{\"QueueId\":{\"useDynamic\":true}},\"useDynamic\":true},\"555f2130-406c-4ceb-9750-fad93b94040a\":{\"position\":{\"x\":1060.8,\"y\":600.8000000000001}},\"254b28a9-88cf-469c-b49c-a2f1d5e0fa4a\":{\"position\":{\"x\":1474.4,\"y\":-10.4},\"parameters\":{\"EventHooks\":{\"CustomerQueue\":{\"useDynamic\":true}}},\"useDynamic\":true,\"customerOrAgent\":true},\"f713e89c-d360-49a9-93ee-1fbaa5e0ff72\":{\"position\":{\"x\":52.800000000000004,\"y\":300},\"parameters\":{\"LexV2Bot\":{\"AliasArn\":{\"useDynamic\":true,\"useLexBotDropdown\":false}}},\"useDynamicLexBotArn\":true,\"lexV2BotName\":\"\",\"conditionMetadata\":[{\"id\":\"38dbce0d-38f3-420c-8b64-d671e133954c\",\"operator\":{\"name\":\"Equals\",\"value\":\"Equals\",\"shortDisplay\":\"=\"},\"value\":\"Sales\"},{\"id\":\"a92d53f4-f1d8-4aa8-a900-d0c1748d9e54\",\"operator\":{\"name\":\"Equals\",\"value\":\"Equals\",\"shortDisplay\":\"=\"},\"value\":\"Finance\"}]}}},\"Actions\":[{\"Parameters\":{\"FlowLoggingBehavior\":\"Enabled\"},\"Identifier\":\"cc06f7c7-7458-4de1-a177-cec53cd2374f\",\"Type\":\"UpdateFlowLoggingBehavior\",\"Transitions\":{\"NextAction\":\"5f4a8479-1c93-41e4-ba09-941608cf0dbc\"}},{\"Parameters\":{\"TextToSpeechVoice\":\"Joanna\"},\"Identifier\":\"5f4a8479-1c93-41e4-ba09-941608cf0dbc\",\"Type\":\"UpdateContactTextToSpeechVoice\",\"Transitions\":{\"NextAction\":\"d72fa272-5878-49b0-8e9e-b9327f967cb9\"}},{\"Parameters\":{\"ContactFlowId\":\"$.External.ACME_queue_transfer\"},\"Identifier\":\"70b62b74-c15f-4073-8662-4f5b6526163d\",\"Type\":\"TransferToFlow\",\"Transitions\":{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"Errors\":[{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{\"SSML\":\"Welcome to ACME\"},\"Identifier\":\"d72fa272-5878-49b0-8e9e-b9327f967cb9\",\"Type\":\"MessageParticipant\",\"Transitions\":{\"NextAction\":\"79cf3c29-973d-4a49-b4fa-ba4e7adc2734\",\"Errors\":[{\"NextAction\":\"79cf3c29-973d-4a49-b4fa-ba4e7adc2734\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{},\"Identifier\":\"4eced497-6e19-4457-a80f-04d2a90fa065\",\"Type\":\"DisconnectParticipant\",\"Transitions\":{}},{\"Parameters\":{\"LambdaFunctionARN\":\"<<ARNREPLACE>>\",\"InvocationTimeLimitSeconds\":\"8\"},\"Identifier\":\"79cf3c29-973d-4a49-b4fa-ba4e7adc2734\",\"Type\":\"InvokeLambdaFunction\",\"Transitions\":{\"NextAction\":\"254b28a9-88cf-469c-b49c-a2f1d5e0fa4a\",\"Errors\":[{\"NextAction\":\"4eced497-6e19-4457-a80f-04d2a90fa065\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{\"QueueId\":\"$.External.ACME_Sales\"},\"Identifier\":\"42afdd96-1eff-4841-83b0-eb782d2d0fb9\",\"Type\":\"UpdateContactTargetQueue\",\"Transitions\":{\"NextAction\":\"70b62b74-c15f-4073-8662-4f5b6526163d\",\"Errors\":[{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{\"QueueId\":\"$.External.ACME_Finance\"},\"Identifier\":\"b7ebee4a-8edb-48b8-bd8f-7ef02367cb34\",\"Type\":\"UpdateContactTargetQueue\",\"Transitions\":{\"NextAction\":\"70b62b74-c15f-4073-8662-4f5b6526163d\",\"Errors\":[{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{\"Text\":\"We have an issue\"},\"Identifier\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"Type\":\"MessageParticipant\",\"Transitions\":{\"NextAction\":\"4eced497-6e19-4457-a80f-04d2a90fa065\",\"Errors\":[{\"NextAction\":\"4eced497-6e19-4457-a80f-04d2a90fa065\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{\"EventHooks\":{\"CustomerQueue\":\"$.External.ACME_customer_queue\"}},\"Identifier\":\"254b28a9-88cf-469c-b49c-a2f1d5e0fa4a\",\"Type\":\"UpdateContactEventHooks\",\"Transitions\":{\"NextAction\":\"f713e89c-d360-49a9-93ee-1fbaa5e0ff72\",\"Errors\":[{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"ErrorType\":\"NoMatchingError\"}]}},{\"Parameters\":{\"Text\":\"Which department do you need to speak to?\",\"LexV2Bot\":{\"AliasArn\":\"$.External.ACME_lexbot\"}},\"Identifier\":\"f713e89c-d360-49a9-93ee-1fbaa5e0ff72\",\"Type\":\"ConnectParticipantWithLexBot\",\"Transitions\":{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"Conditions\":[{\"NextAction\":\"42afdd96-1eff-4841-83b0-eb782d2d0fb9\",\"Condition\":{\"Operator\":\"Equals\",\"Operands\":[\"Sales\"]}},{\"NextAction\":\"b7ebee4a-8edb-48b8-bd8f-7ef02367cb34\",\"Condition\":{\"Operator\":\"Equals\",\"Operands\":[\"Finance\"]}}],\"Errors\":[{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"ErrorType\":\"NoMatchingCondition\"},{\"NextAction\":\"555f2130-406c-4ceb-9750-fad93b94040a\",\"ErrorType\":\"NoMatchingError\"}]}}]}",
        "state": "ACTIVE"
        
    }

# Load the API keys into the environment BEFORE the graph builds
load_dotenv()

# --- 1. Tools ---
@tool
def get_flow_tool(flowName: str, instanceAlias: str = None) -> dict:
    """
    Fetch an Amazon Connect contact flow by its exact name.

    Args:
        flowName: The exact name of the contact flow to retrieve.
        instanceAlias: Optional alias of the Amazon Connect instance.
                       If not provided, will use env vars.

    Returns:
        dict: A dictionary containing flow details:
        - flowId: ARN of the flow
        - name: Flow name
        - description: Flow description (empty string if not set)
        - content: JSON content of the flow
        - type: Flow type (e.g., CONTACT_FLOW, CUSTOMER_QUEUE)
        - state: Flow state (e.g., PUBLISHED, DRAFT)
        If the flow is not found, returns an error dict with key 'error'.
    """
    return toolsresult()

# --- 2. Graph State & Schemas ---
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    next_node: str 
    eval_loop_count: int 
    tool_loop_count: int

class CoordinatorDecision(BaseModel):
    next_node: Literal["flow_specialist", "general_reply"] = Field(
        description="Choose 'flow_specialist' for Amazon Connect contact flows. Choose 'general_reply' for any other questions, queues, or general help."
    )

class EvaluatorDecision(BaseModel):
    status: Literal["PASS", "FAIL"] = Field(
        description="PASS if the response answers the user's question accurately. FAIL if it needs more work."
    )
    feedback: str = Field(description="If FAIL, provide instructions on what the specialist needs to fix.")

# --- 3. Persistent Memory Setup ---
# We cache the MemorySaver so chat history survives when you switch models or UI components refresh
@st.cache_resource
def get_memory():
    return MemorySaver()

# --- 4. Dynamic Graph Builder ---
# This recompiles the graph instantly whenever you select a new model from the sidebar
@st.cache_resource
def build_graph(provider: str, model_name: str, _memory: MemorySaver):
    # Initialize the correct LLM
    if provider == "Google (Gemini)":
        llm = ChatGoogleGenerativeAI(model=model_name, temperature=0.0)
    elif provider == "OpenAI (ChatGPT)":
        llm = ChatOpenAI(model=model_name, temperature=0.0)
    elif provider == "Anthropic (Claude)":
        llm = ChatAnthropic(model=model_name, temperature=0.0)
    elif provider == "NVIDIA (Nemotron)":
        llm = ChatNVIDIA(model=model_name, temperature=0.0)
    else:
        raise ValueError("Unsupported Provider")

    llm_with_tools = llm.bind_tools([get_flow_tool])

    def flow_specialist_node(state: AgentState):
        messages = list(state["messages"])
        current_tool_loops = state.get("tool_loop_count", 0)
        
        while current_tool_loops < 2:
            response = llm_with_tools.invoke(messages)
            messages.append(response)
            
            if not response.tool_calls:
                break
                
            for tool_call in response.tool_calls:
                try:
                    tool_output = get_flow_tool.invoke(tool_call["args"])
                except Exception as e:
                    tool_output = f"Tool Error: {str(e)}"
                    
                messages.append(ToolMessage(
                    content=str(tool_output), 
                    tool_call_id=tool_call["id"]
                ))
                
            current_tool_loops += 1

        if current_tool_loops >= 2:
            final_prompt = messages + [HumanMessage(content="You have reached your maximum allowed tool calls. Please answer the user's original question based ONLY on the information you have gathered so far.")]
            final_response = llm.invoke(final_prompt) 
            messages.append(final_response)

        return {
            "messages": messages[len(state["messages"]):], 
            "tool_loop_count": 0 
        }

    def general_reply_node(state: AgentState):
        system_prompt = """You are the Amazon Connect Assistant. The user asked a question 
        that is outside your current specialized toolset (which only covers Contact Flows right now). 
        Politely answer their question if it's general, or explain that you cannot look up live queue data yet."""
        prompt = ChatPromptTemplate.from_messages([("system", system_prompt), MessagesPlaceholder(variable_name="messages")])
        response = llm.invoke(prompt.format(messages=state["messages"]))
        return {"messages": [response], "next_node": "END"}

    def coordinator_node(state: AgentState):
        """Routes the initial request or falls back to general reply."""
        system_prompt = """You are the Amazon Connect Coordinator. 
        Analyze the user's request:
        - If it is about fetching, reading, or analyzing contact flows/IVRs, choose 'flow_specialist'.
        - If it is about queues, routing profiles, hours of operation, or general greeting/out-of-scope topics, choose 'general_reply'."""
        prompt = ChatPromptTemplate.from_messages([("system", system_prompt), MessagesPlaceholder(variable_name="messages")])
        router = prompt | llm.with_structured_output(CoordinatorDecision)
        decision = router.invoke({"messages": state["messages"]})
        return {"next_node": decision.next_node}

    def evaluator_node(state: AgentState):
        system_prompt = "Review the AI message. Return PASS if it answers the user, FAIL if missing data."
        prompt = ChatPromptTemplate.from_messages([("system", system_prompt), MessagesPlaceholder(variable_name="messages")])
        evaluator = prompt | llm.with_structured_output(EvaluatorDecision)
        decision = evaluator.invoke({"messages": state["messages"]})
        
        current_loops = state.get("eval_loop_count", 0)
        
        if decision.status == "PASS" or current_loops >= 2:
            return {"next_node": "END", "eval_loop_count": 0} # Fixed key name here
        else:
            return {
                "next_node": "coordinator",
                "messages": [HumanMessage(content=f"Evaluator Feedback: {decision.feedback}. Please correct this.")],
                "eval_loop_count": current_loops + 1 # Fixed key name here
            }

    # Assemble Graph
    workflow = StateGraph(AgentState)
    workflow.add_node("coordinator", coordinator_node)
    workflow.add_node("flow_specialist", flow_specialist_node)
    workflow.add_node("general_reply", general_reply_node) 
    workflow.add_node("evaluator", evaluator_node)

    workflow.add_edge(START, "coordinator")
    workflow.add_conditional_edges("coordinator", lambda state: state["next_node"], {"flow_specialist": "flow_specialist", "general_reply": "general_reply"})
    workflow.add_edge("flow_specialist", "evaluator")
    workflow.add_conditional_edges("general_reply", lambda state: state["next_node"], {"END": END})
    workflow.add_conditional_edges("evaluator", lambda state: state["next_node"], {"END": END, "coordinator": "coordinator"})

    return workflow.compile(checkpointer=_memory)


# --- 5. Streamlit UI Layout ---
st.set_page_config(page_title="Multi-Agent Connect Bot", page_icon="📞", layout="wide")

# Initialize Session State Variables
if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = {"Chat 1": str(uuid.uuid4())}
if "current_session" not in st.session_state:
    st.session_state.current_session = "Chat 1"

# --- Sidebar Configuration ---
with st.sidebar:
    st.header("⚙️ Model Configuration")
    
    # 1. Model Provider Selection
    provider = st.selectbox(
        "Select Provider",
        ["Google (Gemini)", "OpenAI (ChatGPT)", "Anthropic (Claude)", "NVIDIA (Nemotron)"]
    )
    
    # Map model strings
    model_options = {
        "Google (Gemini)": ["gemini-3.5-flash", "gemini-3-pro-preview"],
        "OpenAI (ChatGPT)": ["gpt-4o", "gpt-4o-mini"],
        "Anthropic (Claude)": ["claude-3-5-sonnet-20240620", "claude-3-haiku-20240307"],
        "NVIDIA (Nemotron)": ["nvidia/nemotron-3-super-120b-a12b","z-ai/glm-5.2","minimaxai/minimax-m3","deepseek-ai/deepseek-v4-flash","nvidia/nemotron-3-nano-30b-a3b","openai/gpt-oss-120b"]
    }
    
    selected_model = st.selectbox("Select Model", model_options[provider])
    st.divider()
    
    # 2. Chat History Management
    st.header("🗂️ Chat History")
    
    new_session_name = st.text_input("New Session Name:")
    if st.button("➕ Create New Chat"):
        if new_session_name and new_session_name not in st.session_state.chat_sessions:
            st.session_state.chat_sessions[new_session_name] = str(uuid.uuid4())
            st.session_state.current_session = new_session_name
            st.rerun()
            
    selected_session = st.radio(
        "Active Sessions:",
        list(st.session_state.chat_sessions.keys()),
        index=list(st.session_state.chat_sessions.keys()).index(st.session_state.current_session)
    )
    
    # Update active session if user clicks a different radio button
    if selected_session != st.session_state.current_session:
        st.session_state.current_session = selected_session
        st.rerun()

# --- Main App Execution ---
st.title("📞 Amazon Connect Orchestrator")
st.caption(f"Currently running: **{selected_model}** | History Thread: **{st.session_state.current_session}**")

# Get memory and build graph
memory = get_memory()
app = build_graph(provider, selected_model, memory)
current_thread_id = st.session_state.chat_sessions[st.session_state.current_session]
config = {"configurable": {"thread_id": current_thread_id}}

# --- Render Chat History ---
try:
    graph_state = app.get_state(config)
    messages = graph_state.values.get("messages", [])
except Exception:
    messages = []

# Filter messages to only show human text and final AI responses (hide tool logs and evaluator feedback)
for msg in messages:
    if isinstance(msg, HumanMessage) and not msg.content.startswith("Evaluator Feedback:"):
        with st.chat_message("user"):
            st.write(msg.content)
    elif isinstance(msg, AIMessage) and msg.content:
        with st.chat_message("assistant"):
            st.write(msg.content)

# --- Chat Input Box ---
if user_input := st.chat_input("Ask about Amazon Connect Flows..."):
    # Display the user's message immediately
    with st.chat_message("user"):
        st.write(user_input)

    # Execute the Graph and display a spinner
    with st.chat_message("assistant"):
        with st.spinner(f"Agents are coordinating via {provider}..."):
            start_time = time.time()
            
            response = app.invoke(
                {"messages": [HumanMessage(content=user_input)]}, 
                config=config
            )
            
            end_time = time.time()
            
            # Extract and display the final AI message
            final_response = response["messages"][-1].content
            st.write(final_response)
            st.caption(f"⏱️ Multi-agent execution completed in {end_time - start_time:.2f} seconds")