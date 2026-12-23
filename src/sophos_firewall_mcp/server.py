"""Main MCP server entrypoint for Sophos Firewall MCP (mcp 2.x, MCPServer)."""

import functools
import inspect
from typing import Annotated, Any, Callable, List, Optional, Union
from pydantic import Field
from mcp.server.mcpserver import MCPServer
from mcp.types import Tool, ToolAnnotations

from sophos_firewall_mcp import prompts, resources
from sophos_firewall_mcp.router import get_router
from sophos_firewall_mcp.tools import (
    firewall_rules,
    hosts_objects,
    nat_rules,
    raw_api,
    services_objects,
    system,
    users_auth,
    vpn,
)

# Initialize MCP Server
mcp = MCPServer(
    "Sophos Firewall MCP Server",
    instructions=(
        "Sophos Firewall MCP Server provides tools to monitor system status, "
        "manage firewall rules, host objects, service definitions, NAT rules, "
        "user accounts, and VPN policies on Sophos Firewall (SFOS) appliances."
    ),
)

# Register resources & diagnostic prompts
resources.register(mcp)
prompts.register(mcp)

# -----------------------------------------------------------------------------
# Register Domain Tools with ToolAnnotations (stripping internal `client` DI arg)
# -----------------------------------------------------------------------------


def _register_tool(
    fn: Callable[..., Any],
    *,
    annotations: ToolAnnotations,
) -> Callable[..., Any]:
    """Register an async domain tool without exposing its internal `client` param."""
    sig = inspect.signature(fn)
    params = [p for name, p in sig.parameters.items() if name != "client"]

    @functools.wraps(fn)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        return await fn(*args, **kwargs)

    wrapper.__signature__ = sig.replace(parameters=params)  # type: ignore[attr-defined]
    fn_annotations = dict(getattr(fn, "__annotations__", {}))
    fn_annotations.pop("client", None)
    wrapper.__annotations__ = fn_annotations
    return mcp.tool(annotations=annotations)(wrapper)


# Low-Level Generic API Tool
_register_tool(
    raw_api.sophos_raw_api_request,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=False
    ),
)

# System & Status Tools
_register_tool(system.sophos_get_system_info, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(system.sophos_get_service_status, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(system.sophos_get_interface_list, annotations=ToolAnnotations(read_only_hint=True))

# Firewall Rules Tools
_register_tool(
    firewall_rules.sophos_list_firewall_rules,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    firewall_rules.sophos_get_firewall_rule,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    firewall_rules.sophos_create_firewall_rule,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    firewall_rules.sophos_update_firewall_rule,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=True
    ),
)
_register_tool(
    firewall_rules.sophos_update_firewall_rule_status,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=True
    ),
)
_register_tool(
    firewall_rules.sophos_delete_firewall_rule,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)

# Host & Network Object Tools
_register_tool(hosts_objects.sophos_list_ip_hosts, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(hosts_objects.sophos_get_ip_host, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(
    hosts_objects.sophos_create_ip_host,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    hosts_objects.sophos_delete_ip_host,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)
_register_tool(
    hosts_objects.sophos_list_ip_host_groups,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    hosts_objects.sophos_create_ip_host_group,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    hosts_objects.sophos_delete_ip_host_group,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)
_register_tool(
    hosts_objects.sophos_list_fqdn_hosts,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    hosts_objects.sophos_create_fqdn_host,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    hosts_objects.sophos_delete_fqdn_host,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)

# Service & Protocol Tools
_register_tool(
    services_objects.sophos_list_services,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    services_objects.sophos_get_service,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    services_objects.sophos_create_service,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    services_objects.sophos_delete_service,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)
_register_tool(
    services_objects.sophos_list_service_groups,
    annotations=ToolAnnotations(read_only_hint=True),
)
_register_tool(
    services_objects.sophos_create_service_group,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    services_objects.sophos_delete_service_group,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)

# NAT Rules Tools
_register_tool(nat_rules.sophos_list_nat_rules, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(nat_rules.sophos_get_nat_rule, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(
    nat_rules.sophos_create_nat_rule,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    nat_rules.sophos_update_nat_rule,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=True
    ),
)
_register_tool(
    nat_rules.sophos_delete_nat_rule,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)

# User Accounts & Auth Tools
_register_tool(users_auth.sophos_list_users, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(users_auth.sophos_get_user, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(
    users_auth.sophos_create_user,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=False, idempotent_hint=False
    ),
)
_register_tool(
    users_auth.sophos_delete_user,
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True
    ),
)
_register_tool(users_auth.sophos_list_live_users, annotations=ToolAnnotations(read_only_hint=True))

# VPN Management Tools
_register_tool(vpn.sophos_list_ipsec_vpns, annotations=ToolAnnotations(read_only_hint=True))
_register_tool(vpn.sophos_list_sslvpn_policies, annotations=ToolAnnotations(read_only_hint=True))

# Lazy Tool Router Initialization
_router: Optional[Any] = None
_router_initialized: bool = False


async def get_initialized_router() -> Optional[Any]:
    """Lazy initialize and index the semantic tool router if enabled."""
    global _router, _router_initialized
    if _router_initialized:
        return _router

    r = get_router()
    if r is not None:
        all_registered_tools = await mcp.list_tools()
        r.index([(t.name, t.description or "") for t in all_registered_tools])
        _router = r
    _router_initialized = True
    return _router


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
async def route_tools(
    query: Annotated[str, Field(description="Natural-language task description or question.")],
    top_k: Annotated[int, Field(description="Maximum number of matching tools to return (default 5).")] = 5,
) -> Union[List[Tool], str]:
    """Find relevant Sophos Firewall tools matching a natural language prompt.

    Args:
        query: Natural language task description or question.
        top_k: Number of relevant tools to return. Default is 5.

    Returns:
        List of matching tool schema definitions or status string.
    """
    router = await get_initialized_router()
    if router is None:
        return "Tool routing is not enabled."
    tool_names = router.search(query, top_k=top_k)
    all_tools = await mcp.list_tools()
    name_map = {t.name: t for t in all_tools}
    return [name_map[n] for n in tool_names if n in name_map]


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False))
async def call_routed_tool(
    tool_name: Annotated[str, Field(description="Exact name of the registered tool to invoke.")],
    arguments: Annotated[
        Optional[dict[str, Any]],
        Field(description="Optional dictionary of keyword arguments to pass to the tool."),
    ] = None,
) -> Any:
    """Dynamically execute a routed tool by name with arguments.

    Args:
        tool_name: Name of the registered tool to call.
        arguments: Optional dictionary of arguments to pass to the tool function.

    Returns:
        Result of the executed tool function.
    """
    router = await get_initialized_router()
    if router is None:
        return "Tool routing is not enabled."
    return await mcp.call_tool(tool_name, arguments or {})


def main() -> None:
    """Entry point for running the Sophos Firewall MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
