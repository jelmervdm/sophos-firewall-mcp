"""MCP resources providing static/read-only access to Sophos Firewall data."""

import json
from mcp.server.mcpserver import MCPServer
from sophos_firewall_mcp.client import SophosFirewallClient
from sophos_firewall_mcp.tools.system import (
    sophos_get_service_status,
    sophos_get_system_info,
)


def register(mcp: MCPServer) -> None:
    """Register Sophos Firewall resources on the MCP server instance."""

    @mcp.resource("sophos://system/info")
    async def get_system_info_resource() -> str:
        """Resource providing appliance API version, hostname, and administrative settings."""
        async with SophosFirewallClient() as client:
            info = await sophos_get_system_info(client=client)
        return json.dumps(info, indent=2)

    @mcp.resource("sophos://interfaces")
    async def get_interfaces_resource() -> str:
        """Resource providing network interface configuration, zones, and link state."""
        async with SophosFirewallClient() as client:
            interfaces = await client.get_tag("Interface")
        return json.dumps(interfaces, indent=2)

    @mcp.resource("sophos://services/status")
    async def get_service_status_resource() -> str:
        """Resource providing operational status of core firewall background services."""
        async with SophosFirewallClient() as client:
            services = await sophos_get_service_status(client=client)
        return json.dumps(services, indent=2)
