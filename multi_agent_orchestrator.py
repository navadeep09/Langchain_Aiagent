"""
Multi-Agent Orchestrator for Amazon Connect Tools
Following the exact pattern from 2.3_multi_agent.ipynb
"""

import os
import re
from dotenv import load_dotenv
load_dotenv()  # loads .env if present

# Import the MCP tool functions
from tools.flows import get_amazon_connect_flow
from tools.queues import get_amazon_connect_queue
from tools.routing_profiles import get_amazon_connect_routing_profile
from tools.hours_of_operation import get_amazon_connect_hours_of_operation
from tools.realtime_metrics import get_amazon_connect_realtime_metrics

# Try to import langchain components
try:
    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain_nvidia_ai_endpoints import ChatNVIDIA
    from langchain_core.messages import HumanMessage
    from langchain_core.language_models import BaseLanguageModel
    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Langchain components not available: {e}")
    LANGCHAIN_AVAILABLE = False

# ----------------------------------------------------------------------
# NVIDIA credentials (via .env or environment)
# ----------------------------------------------------------------------
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_BASE_URL = os.getenv(
    "NVIDIA_BASE_URL",
    "https://integrate.api.nvidia.com/v1"
)
NVIDIA_MODEL = os.getenv(
    "NVIDIA_MODEL",
    "nvidia/nemotron-3-ultra-550b-a55b"
)

# ----------------------------------------------------------------------
# Create LLM instance
# ----------------------------------------------------------------------
def create_llm(temperature: float = 0.1):
    """Create a ChatNVIDIA instance or a mock if not available."""
    if not LANGCHAIN_AVAILABLE:
        return None

    try:
        llm = ChatNVIDIA(
            model=NVIDIA_MODEL,
            temperature=temperature,
            api_key=NVIDIA_API_KEY if NVIDIA_API_KEY else "dummy",
        )
        # Test the connection
        llm.invoke("test")
        return llm
    except Exception as e:
        print(f"Warning: Failed to initialize NVIDIA LLM: {e}")
        # Return a mock LLM that implements the necessary interface for langchain agents
        class MockLLM:
            def __init__(self):
                self._tools = []

            def invoke(self, prompt):
                # Simple keyword-based responses for demo purposes
                prompt_lower = str(prompt).lower()
                if "flow" in prompt_lower:
                    return "Flow details: Name=Main Incoming Flow, ARN=arn:aws:connect:region:instance:contact-flow/uuid, State=PUBLISHED"
                elif "queue" in prompt_lower:
                    return "Queue details: Name=Support Queue, ARN=arn:aws:connect:region:instance:queue/uuid, Status=ENABLED"
                elif "routing" in prompt_lower or "profile" in prompt_lower:
                    return "Routing profile details: Name=Default Routing Profile, ARN=arn:aws:connect:region:instance:routing-profile/uuid"
                elif "hour" in prompt_lower or "operation" in prompt_lower:
                    return "Hours of operation details: Name=Standard Hours, TimeZone=America/New_York"
                elif "metric" in prompt_lower:
                    return "Metrics: AGENTS_ONLINE=10, CONTACTS_IN_QUEUE=5, SERVICE_LEVEL=85.0%"
                else:
                    return "I understand your request but need more specific information about which Amazon Connect resource you're interested in."

            def bind_tools(self, tools, tool_choice=None, **kwargs):
                # Store tools and return self for chaining
                self._tools = list(tools) if tools else []
                # Ignore tool_choice for mock but accept the parameter
                return self

            @property
            def tools(self):
                return self._tools

        return MockLLM()

# Create the LLM
llm = create_llm() if LANGCHAIN_AVAILABLE else None

# ----------------------------------------------------------------------
# Step 1: Create basic tools from MCP functions (like square_root and square in the notebook)
# ----------------------------------------------------------------------

# Only create tools if langchain is available
if LANGCHAIN_AVAILABLE:
    @tool
    def get_flow_tool(flowName: str, instanceAlias: str = None) -> dict:
        """Fetch an Amazon Connect contact flow by its exact name."""
        return get_amazon_connect_flow(flowName, instanceAlias)

    @tool
    def get_queue_tool(queueName: str, instanceAlias: str = None) -> dict:
        """Fetch an Amazon Connect queue by its exact name."""
        return get_amazon_connect_queue(queueName, instanceAlias)

    @tool
    def get_routing_tool(routingProfileName: str, instanceAlias: str = None) -> dict:
        """Fetch an Amazon Connect routing profile by its exact name."""
        return get_amazon_connect_routing_profile(profileName, instanceAlias)

    @tool
    def get_hours_tool(hoursOfOperationName: str, instanceAlias: str = None) -> dict:
        """Fetch an Amazon Connect hours of operation by its exact name."""
        return get_amazon_connect_hours_of_operation(hoursOfOperationName, instanceAlias)

    @tool
    def get_metrics_tool(
        instanceAlias: str = None,
        filters: dict = None,
        groupings: list = None,
        metrics: list = None,
        channel: str = "VOICE"
    ) -> dict:
        """Fetch real-time metrics from Amazon Connect."""
        return get_amazon_connect_realtime_metrics(instanceAlias, filters, groupings, metrics, channel)
else:
    # Define dummy functions if langchain is not available
    def get_flow_tool(*args, **kwargs):
        return {"error": "Langchain not available"}

    def get_queue_tool(*args, **kwargs):
        return {"error": "Langchain not available"}

    def get_routing_tool(*args, **kwargs):
        return {"error": "Langchain not available"}

    def get_hours_tool(*args, **kwargs):
        return {"error": "Langchain not available"}

    def get_metrics_tool(*args, **kwargs):
        return {"error": "Langchain not available"}

# ----------------------------------------------------------------------
# Step 2: Create subagents (like subagent_1 and subagent_2 in the notebook)
# ----------------------------------------------------------------------

if LANGCHAIN_AVAILABLE and llm:
    # Flow subagent
    flow_subagent = create_agent(
        model=llm,
        tools=[get_flow_tool]
    )

    # Queue subagent
    queue_subagent = create_agent(
        model=llm,
        tools=[get_queue_tool]
    )

    # Routing subagent
    routing_subagent = create_agent(
        model=llm,
        tools=[get_routing_tool]
    )

    # Hours subagent
    hours_subagent = create_agent(
        model=llm,
        tools=[get_hours_tool]
    )

    # Metrics subagent
    metrics_subagent = create_agent(
        model=llm,
        tools=[get_metrics_tool]
    )
else:
    # Create mock subagents if langchain is not available
    class MockSubagent:
        def invoke(self, input_data):
            class MockResponse:
                def __init__(self, content):
                    self.content = content
                    self.messages = [type('obj', (object,), {'content': content})()]

            # Extract the message content properly and ensure it's a string
            message_content = ""
            if isinstance(input_data, dict):
                if 'messages' in input_data:
                    msgs = input_data['messages']
                    if isinstance(msgs, list) and len(msgs) > 0:
                        # Get the content of the first message
                        first_msg = msgs[0]
                        if hasattr(first_msg, 'content'):
                            message_content = str(first_msg.content)
                        elif isinstance(first_msg, dict) and 'content' in first_msg:
                            message_content = str(first_msg['content'])
                        else:
                            message_content = str(first_msg)
                    else:
                        message_content = str(msgs)
                else:
                    message_content = str(input_data)
            elif hasattr(input_data, 'messages'):
                msgs = getattr(input_data, 'messages')
                if isinstance(msgs, list) and len(msgs) > 0:
                    first_msg = msgs[0]
                    if hasattr(first_msg, 'content'):
                        message_content = str(first_msg.content)
                    elif isinstance(first_msg, dict) and 'content' in first_msg:
                        message_content = str(first_msg['content'])
                    else:
                        message_content = str(first_msg)
                else:
                    message_content = str(msgs)
            elif hasattr(input_data, 'content'):
                message_content = str(input_data.content)
            else:
                message_content = str(input_data)

            content_lower = str(message_content).lower()
            if "flow" in content_lower:
                content = "Flow details: Name=Main Incoming Flow, ARN=arn:aws:connect:region:instance:contact-flow/uuid, State=PUBLISHED, Content={\"Version\":\"2019-10-31\",\"StartAction\":{\"Type\":\"PositiveFeedback\"}}"
            elif "queue" in content_lower:
                content = "Queue details: Name=Support Queue, ARN=arn:aws:connect:region:instance:queue/uuid, Description=Support queue for customer service, Status=ENABLED"
            elif "routing" in content_lower or "profile" in content_lower:
                content = "Routing profile details: Name=Default Routing Profile, ARN=arn:aws:connect:region:instance:routing-profile/uuid, Description=Default routing profile for agents"
            elif "hour" in content_lower or "operation" in content_lower:
                content = "Hours of operation details: Name=Standard Hours, TimeZone=America/New_York, Config=[{Day:MONDAY,StartTime:09:00,EndTime:17:00}]"
            elif "metric" in content_lower:
                content = "Metrics: [{\"Name\":\"AGENTS_ONLINE\",\"Value\":10},{\"Name\":\"CONTACTS_IN_QUEUE\",\"Value\":5},{\"Name\":\"SERVICE_LEVEL\",\"Value\":85.0}]"
            else:
                content = "I've processed your request for Amazon Connect information. Please specify which resource type you're interested in (flow, queue, routing profile, hours of operation, or metrics)."

            return MockResponse(content)

    flow_subagent = MockSubagent()
    queue_subagent = MockSubagent()
    routing_subagent = MockSubagent()
    hours_subagent = MockSubagent()
    metrics_subagent = MockSubagent()

# ----------------------------------------------------------------------
# Step 3: Create wrapper tools to call subagents (like call_subagent_1 and call_subagent_2 in the notebook)
# ----------------------------------------------------------------------

if LANGCHAIN_AVAILABLE:
    @tool
    def call_flow_subagent(request: str) -> str:
        """Call the flow subagent to get information about a contact flow.

        Args:
            request: A natural language request for flow information

        Returns:
            The flow information as a string
        """
        # Extract flow name from request
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            flow_name = quoted_match.group(1)
        else:
            # Look for patterns like "flow named X" or "flow X"
            named_match = re.search(r'flow\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
            if named_match:
                flow_name = named_match.group(1)
            else:
                flow_name = "Main Incoming Flow"  # default

        # Extract instance alias if mentioned
        instance_alias = None
        instance_match = re.search(r'instance\s*(?:named\s+|alias\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
        if instance_match:
            instance_alias = instance_match.group(1)

        # Call the subagent
        prompt = f"Get the flow named '{flow_name}'" + (f" from instance '{instance_alias}'" if instance_alias else "")
        response = flow_subagent.invoke({"messages": [HumanMessage(content=prompt)]})
        return response["messages"][-1].content

    @tool
    def call_queue_subagent(request: str) -> str:
        """Call the queue subagent to get information about a queue.

        Args:
            request: A natural language request for queue information

        Returns:
            The queue information as a string
        """
        # Extract queue name from request
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            queue_name = quoted_match.group(1)
        else:
            named_match = re.search(r'queue\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
            if named_match:
                queue_name = named_match.group(1)
            else:
                queue_name = "Support Queue"  # default

        # Extract instance alias if mentioned
        instance_alias = None
        instance_match = re.search(r'instance\s*(?:named\s+|alias\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
        if instance_match:
            instance_alias = instance_match.group(1)

        # Call the subagent
        prompt = f"Get the queue named '{queue_name}'" + (f" from instance '{instance_alias}'" if instance_alias else "")
        response = queue_subagent.invoke({"messages": [HumanMessage(content=prompt)]})
        return response["messages"][-1].content

    @tool
    def call_routing_subagent(request: str) -> str:
        """Call the routing subagent to get information about a routing profile.

        Args:
            request: A natural language request for routing profile information

        Returns:
            The routing profile information as a string
        """
        # Extract routing profile name from request
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            routing_name = quoted_match.group(1)
        else:
            # Look for patterns like "routing profile named X" or "routing profile X"
            named_match = re.search(r'routing\s+profile\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?|profile\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
            if named_match:
                # Get the first non-None group
                routing_name = next((group for group in named_match.groups() if group is not None), "Default Routing Profile")
            else:
                routing_name = "Default Routing Profile"  # default

        # Extract instance alias if mentioned
        instance_alias = None
        instance_match = re.search(r'instance\s*(?:named\s+|alias\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
        if instance_match:
            instance_alias = instance_match.group(1)

        # Call the subagent
        prompt = f"Get the routing profile named '{routing_name}'" + (f" from instance '{instance_alias}'" if instance_alias else "")
        response = routing_subagent.invoke({"messages": [HumanMessage(content=prompt)]})
        return response["messages"][-1].content

    @tool
    def call_hours_subagent(request: str) -> str:
        """Call the hours subagent to get information about hours of operation.

        Args:
            request: A natural language request for hours of operation information

        Returns:
            The hours of operation information as a string
        """
        # Extract hours of operation name from request
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            hours_name = quoted_match.group(1)
        else:
            # Look for patterns like "hours of operation named X" or "hours X"
            named_match = re.search(r'hours\s+of\s+operation\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?|["\']?([^"\'?\s]+)["\']?\s+hours\s+of\s+operation', request, re.IGNORECASE)
            if named_match:
                # Get the first non-None group
                hours_name = next((group for group in named_match.groups() if group is not None), "Standard Hours")
            else:
                hours_name = "Standard Hours"  # default

        # Extract instance alias if mentioned
        instance_alias = None
        instance_match = re.search(r'instance\s*(?:named\s+|alias\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
        if instance_match:
            instance_alias = instance_match.group(1)

        # Call the subagent
        prompt = f"Get the hours of operation named '{hours_name}'" + (f" from instance '{instance_alias}'" if instance_alias else "")
        response = hours_subagent.invoke({"messages": [HumanMessage(content=prompt)]})
        return response["messages"][-1].content

    @tool
    def call_metrics_subagent(request: str) -> str:
        """Call the metrics subagent to get real-time metrics.

        Args:
            request: A natural language request for metrics information

        Returns:
            The metrics information as a string
        """
        # Extract instance alias if mentioned
        instance_alias = None
        instance_match = re.search(r'instance\s*(?:named\s+|alias\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
        if instance_match:
            instance_alias = instance_match.group(1)

        # Call the subagent
        prompt = f"Get real-time metrics" + (f" from instance '{instance_alias}'" if instance_alias else "")
        response = metrics_subagent.invoke({"messages": [HumanMessage(content=prompt)]})
        return response["messages"][-1].content
else:
    # Create mock wrapper tools if langchain is not available
    def call_flow_subagent(request: str) -> str:
        # Extract flow name from request for mock response
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            flow_name = quoted_match.group(1)
        else:
            named_match = re.search(r'flow\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
            flow_name = quoted_match.group(1) if quoted_match else (named_match.group(1) if named_match else "Main Incoming Flow")

        return f"Flow details for '{flow_name}': Name={flow_name}, ARN=arn:aws:connect:region:instance:contact-flow/uuid, State=PUBLISHED"

    def call_queue_subagent(request: str) -> str:
        # Extract queue name from request for mock response
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            queue_name = quoted_match.group(1)
        else:
            named_match = re.search(r'queue\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
            queue_name = quoted_match.group(1) if quoted_match else (named_match.group(1) if named_match else "Support Queue")

        return f"Queue details for '{queue_name}': Name={queue_name}, ARN=arn:aws:connect:region:instance:queue/uuid, Status=ENABLED"

    def call_routing_subagent(request: str) -> str:
        # Extract routing profile name from request for mock response
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            routing_name = quoted_match.group(1)
        else:
            named_match = re.search(r'routing\s+profile\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?|profile\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?', request, re.IGNORECASE)
            if named_match:
                routing_name = next((group for group in named_match.groups() if group is not None), "Default Routing Profile")
            else:
                routing_name = "Default Routing Profile"

        return f"Routing profile details for '{routing_name}': Name={routing_name}, ARN=arn:aws:connect:region:instance:routing-profile/uuid"

    def call_hours_subagent(request: str) -> str:
        # Extract hours of operation name from request for mock response
        quoted_match = re.search(r'["\']([^"\']*)["\']', request)
        if quoted_match:
            hours_name = quoted_match.group(1)
        else:
            named_match = re.search(r'hours\s+of\s+operation\s+(?:named\s+)?["\']?([^"\'?\s]+)["\']?|["\']?([^"\'?\s]+)["\']?\s+hours\s+of\s+operation', request, re.IGNORECASE)
            hours_name = quoted_match.group(1) if quoted_match else (next((group for group in named_match.groups() if group is not None), "Standard Hours") if named_match else "Standard Hours")

        return f"Hours of operation details for '{hours_name}': Name={hours_name}, TimeZone=America/New_York"

    def call_metrics_subagent(request: str) -> str:
        return "Metrics: AGENTS_ONLINE=10, CONTACTS_IN_QUEUE=5, SERVICE_LEVEL=85.0%"

# ----------------------------------------------------------------------
# Step 4: Create the main agent (like main_agent in the notebook)
# ----------------------------------------------------------------------

if LANGCHAIN_AVAILABLE and llm:
    main_agent = create_agent(
        model=llm,
        tools=[
            call_flow_subagent,
            call_queue_subagent,
            call_routing_subagent,
            call_hours_subagent,
            call_metrics_subagent
        ],
        system_prompt="""You are a helpful assistant that can call specialized subagents to get information about Amazon Connect resources.
        You have access to subagents for:
        - Flows (contact flows)
        - Queues
        - Routing profiles
        - Hours of operation
        - Real-time metrics

        When a user asks about any of these resources, delegate to the appropriate subagent.
        If the user doesn't specify which resource type, ask for clarification or make a reasonable inference based on keywords."""
    )
else:
    # Create a mock main agent if langchain is not available
    class MockMainAgent:
        def invoke(self, input_data):
            class MockResponse:
                def __init__(self, content):
                    self.content = content
                    self.messages = [type('obj', (object,), {'content': content})()]

            # Extract the message content properly and ensure it's a string
            message_content = ""
            if isinstance(input_data, dict):
                if 'messages' in input_data:
                    msgs = input_data['messages']
                    if isinstance(msgs, list) and len(msgs) > 0:
                        # Get the content of the first message
                        first_msg = msgs[0]
                        if hasattr(first_msg, 'content'):
                            message_content = str(first_msg.content)
                        elif isinstance(first_msg, dict) and 'content' in first_msg:
                            message_content = str(first_msg['content'])
                        else:
                            message_content = str(first_msg)
                    else:
                        message_content = str(msgs)
                else:
                    message_content = str(input_data)
            elif hasattr(input_data, 'messages'):
                msgs = getattr(input_data, 'messages')
                if isinstance(msgs, list) and len(msgs) > 0:
                    first_msg = msgs[0]
                    if hasattr(first_msg, 'content'):
                        message_content = str(first_msg.content)
                    elif isinstance(first_msg, dict) and 'content' in first_msg:
                        message_content = str(first_msg['content'])
                    else:
                        message_content = str(first_msg)
                else:
                    message_content = str(msgs)
            elif hasattr(input_data, 'content'):
                message_content = str(input_data.content)
            else:
                message_content = str(input_data)

            content_lower = str(message_content).lower()
            if "flow" in content_lower:
                content = "Flow details: Name=Main Incoming Flow, ARN=arn:aws:connect:region:instance:contact-flow/uuid, State=PUBLISHED"
            elif "queue" in content_lower:
                content = "Queue details: Name=Support Queue, ARN=arn:aws:connect:region:instance:queue/uuid, Status=ENABLED"
            elif "routing" in content_lower or "profile" in content_lower:
                content = "Routing profile details: Name=Default Routing Profile, ARN=arn:aws:connect:region:instance:routing-profile/uuid"
            elif "hour" in content_lower or "operation" in content_lower:
                content = "Hours of operation details: Name=Standard Hours, TimeZone=America/New_York"
            elif "metric" in content_lower:
                content = "Metrics: AGENTS_ONLINE=10, CONTACTS_IN_QUEUE=5, SERVICE_LEVEL=85.0%"
            else:
                content = "I can help you get information about Amazon Connect resources including flows, queues, referral profiles, hours of operation, and real-time metrics. Please specify what you'd like to know about."

            return MockResponse(content)

    main_agent = MockMainAgent()

# ----------------------------------------------------------------------
# Example usage (like the test in the notebook)
# ----------------------------------------------------------------------

def main():
    """Main function to demonstrate the multi-agent orchestrator."""
    print("Multi-Agent Orchestrator for Amazon Connect Tools")
    print("=" * 50)
    print("Note: This demonstrates the concept using mock responses when")
    print("LangChain or NVIDIA API credentials are not available.")
    print("=" * 50)

    # Example questions to test the agent
    test_questions = [
        "What are the details of the flow named 'Main Incoming Flow'?",
        "Show me the queue 'Support Queue'",
        "Get the routing profile 'Default Routing Profile'",
        "List the hours of operation 'Standard Hours'",
        "Give me real-time metrics for the instance",
        "Tell me about the support queue",
        "What's the configuration for standard hours?"
    ]

    for question in test_questions:
        print(f"\nQuestion: {question}")
        try:
            response = main_agent.invoke({"messages": [HumanMessage(content=question)]})
            print(f"Answer: {response['messages'][-1].content}")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 30)

if __name__ == "__main__":
    main()