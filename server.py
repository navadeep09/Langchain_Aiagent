"""
MCP Server for Amazon Connect Services
Provides tools to fetch Amazon Connect resources by name:
- Contact flows
- Routing profiles
- Queues
- Hours of operation
- Real-time metrics
"""

from fastmcp import FastMCP
from typing import Optional
from tools.flows import get_amazon_connect_flow
from tools.routing_profiles import get_amazon_connect_routing_profile
from tools.queues import get_amazon_connect_queue
from tools.hours_of_operation import get_amazon_connect_hours_of_operation
from tools.realtime_metrics import get_amazon_connect_realtime_metrics

# Initialize the MCP server
mcp = FastMCP("AmazonConnectFlowMCP")

# Register tools with the MCP server
@mcp.tool()
def get_amazon_connect_flow_wrapper(flowName: str, instanceAlias: Optional[str] = None) -> dict:
    """Wrapper function to register the flow tool with MCP."""
    return get_amazon_connect_flow(flowName, instanceAlias)

@mcp.tool()
def get_amazon_connect_routing_profile_wrapper(routingProfileName: str, instanceAlias: Optional[str] = None) -> dict:
    """Wrapper function to register the routing profile tool with MCP."""
    return get_amazon_connect_routing_profile(routingProfileName, instanceAlias)

@mcp.tool()
def get_amazon_connect_queue_wrapper(queueName: str, instanceAlias: Optional[str] = None) -> dict:
    """Wrapper function to register the queue tool with MCP."""
    return get_amazon_connect_queue(queueName, instanceAlias)

@mcp.tool()
def get_amazon_connect_hours_of_operation_wrapper(hoursOfOperationName: str, instanceAlias: Optional[str] = None) -> dict:
    """Wrapper function to register the hours of operation tool with MCP."""
    return get_amazon_connect_hours_of_operation(hoursOfOperationName, instanceAlias)

@mcp.tool()
def get_amazon_connect_realtime_metrics_wrapper(
    instanceAlias: Optional[str] = None,
    filters: Optional[dict] = None,
    groupings: Optional[list] = None,
    metrics: Optional[list] = None,
    channel: str = "VOICE"
) -> dict:
    """Wrapper function to register the real-time metrics tool with MCP."""
    return get_amazon_connect_realtime_metrics(instanceAlias, filters, groupings, metrics, channel)

if __name__ == "__main__":
    # Run the MCP server
    print("Starting Amazon Connect MCP Server...")
    mcp.run()