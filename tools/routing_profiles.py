from utils import _get_connect_client, _get_instance_id
from typing import Optional, Dict, Any

def get_amazon_connect_routing_profile(routingProfileName: str, instanceAlias: Optional[str] = None) -> Dict[str, Any]:
    """
    Fetch an Amazon Connect routing profile by its exact name.

    Args:
        routingProfileName: The exact name of the routing profile to retrieve.
        instanceAlias: Optional alias of the Amazon Connect instance.
                       If not provided, will use CONNECT_INSTANCE_ID or CONNECT_INSTANCE_ALIAS env vars.

    Returns:
        A dictionary containing routing profile details:
        - routingProfileId: The identifier of the routing profile
        - name: The name of the routing profile
        - description: The description of the routing profile
        - defaultOutboundQueueId: The default outbound queue identifier
        - defaultOutboundQueueName: The name of the default outbound queue
        - agentAvailabilityTimer: The agent availability timer in seconds
        - mediaConcurrencies: The concurrency settings for different media types
        - routingProfileArn: The Amazon Resource Name (ARN) of the routing profile
        If the routing profile is not found, returns an error dict with key 'error'.
    """
    try:
        client = _get_connect_client()
        instance_id = _get_instance_id(client, instanceAlias)

        # List routing profiles (paginated)
        paginator = client.get_paginator('list_routing_profiles')
        routing_profile_summary = None
        for page in paginator.paginate(InstanceId=instance_id):
            for summary in page.get('RoutingProfileSummaryList', []):
                if summary.get('Name') == routingProfileName:
                    routing_profile_summary = summary
                    break
            if routing_profile_summary:
                break

        if not routing_profile_summary:
            return {
                "error": f"Routing profile '{routingProfileName}' not found in instance {instance_id}"
            }

        # Describe the routing profile to get full details
        routing_profile_details = client.describe_routing_profile(
            InstanceId=instance_id,
            RoutingProfileId=routing_profile_summary['Id']
        )
        routing_profile = routing_profile_details['RoutingProfile']

        # Get default outbound queue name if set
        default_outbound_queue_name = ""
        if routing_profile.get('DefaultOutboundQueueId'):
            try:
                queue_details = client.describe_queue(
                    InstanceId=instance_id,
                    QueueId=routing_profile['DefaultOutboundQueueId']
                )
                default_outbound_queue_name = queue_details['Queue']['Name']
            except Exception:
                # If we can't get the queue details, just leave the name empty
                pass

        return {
            "routingProfileId": routing_profile['Id'],
            "name": routing_profile['Name'],
            "description": routing_profile.get('Description', ""),
            "defaultOutboundQueueId": routing_profile.get('DefaultOutboundQueueId'),
            "defaultOutboundQueueName": default_outbound_queue_name,
            "agentAvailabilityTimer": routing_profile.get('AgentAvailabilityTimer'),
            "mediaConcurrencies": routing_profile.get('MediaConcurrencies', []),
            "routingProfileArn": routing_profile['RoutingProfileArn']
        }

    except Exception as e:
        return {"error": str(e)}