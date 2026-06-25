from utils import _get_connect_client, _get_instance_id
from typing import Optional, Dict, Any

def get_amazon_connect_flow(flowName: str, instanceAlias: Optional[str] = None) -> Dict[str, Any]:
    """
    Fetch an Amazon Connect contact flow by its exact name.

    Args:
        flowName: The exact name of the contact flow to retrieve.
        instanceAlias: Optional alias of the Amazon Connect instance.
                       If not provided, will use CONNECT_INSTANCE_ID or CONNECT_INSTANCE_ALIAS env vars.

    Returns:
        A dictionary containing flow details:
        - flowId: ARN of the flow
        - name: Flow name
        - description: Flow description (empty string if not set)
        - content: JSON content of the flow
        - type: Flow type (e.g., CONTACT_FLOW, CUSTOMER_QUEUE)
        - state: Flow state (e.g., PUBLISHED, DRAFT)
        If the flow is not found, returns an error dict with key 'error'.
    """
    try:
        client = _get_connect_client()
        instance_id = _get_instance_id(client, instanceAlias)

        # List contact flows (paginated)
        paginator = client.get_paginator('list_contact_flows')
        flow_summary = None
        for page in paginator.paginate(InstanceId=instance_id, ContactFlowTypes=['CONTACT_FLOW']):
            for summary in page.get('ContactFlowSummaryList', []):
                if summary.get('Name') == flowName:
                    flow_summary = summary
                    break
            if flow_summary:
                break

        if not flow_summary:
            return {
                "error": f"Flow '{flowName}' not found in instance {instance_id}"
            }

        # Describe the flow to get full details
        flow_details = client.describe_contact_flow(
            InstanceId=instance_id,
            ContactFlowId=flow_summary['Id']
        )
        flow = flow_details['ContactFlow']

        return {
            "flowId": flow['Id'],
            "name": flow['Name'],
            "description": flow.get('Description', ""),
            "content": flow['Content'],  # This is a string containing JSON
            "type": flow['Type'],
            "state": flow['State']
        }

    except Exception as e:
        return {"error": str(e)}