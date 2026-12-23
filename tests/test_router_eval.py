"""Offline semantic router Recall@K evaluation for sophos-firewall-mcp."""

import os

import pytest

from sophos_firewall_mcp.server import mcp

GOLDEN_QUERIES = [
    ("get firewall hostname and system API version", "sophos_get_system_info"),
    ("check running firewall daemon and service status", "sophos_get_service_status"),
    ("list network interfaces and IP addresses", "sophos_get_interface_list"),
    ("list all firewall access rules", "sophos_list_firewall_rules"),
    ("enable or disable a firewall rule", "sophos_update_firewall_rule_status"),
    ("create a new IP host object", "sophos_create_ip_host"),
    ("list FQDN host objects", "sophos_list_fqdn_hosts"),
    ("create a TCP or UDP port service definition", "sophos_create_service"),
    ("list NAT port forwarding rules", "sophos_list_nat_rules"),
    ("list currently logged in live users", "sophos_list_live_users"),
    ("list IPsec site-to-site VPN connections", "sophos_list_ipsec_vpns"),
    ("list SSL VPN remote access policies", "sophos_list_sslvpn_policies"),
]

TOP_K = 5
MIN_RECALL = 0.90


@pytest.mark.asyncio
async def test_router_recall_at_k():
    """Verify semantic tool routing surfaces expected tools within top-K results."""
    pytest.importorskip("fastembed")
    from sophos_firewall_mcp.router import ToolRouter

    try:
        router = ToolRouter()
    except Exception as exc:
        if os.environ.get("CI") or os.environ.get("REQUIRE_ROUTER_EVAL"):
            raise
        pytest.skip(f"FastEmbed model unavailable offline: {exc}")

    tools = await mcp.list_tools()
    router.index([(t.name, t.description or "") for t in tools])

    hits = 0
    misses = []
    for query, expected in GOLDEN_QUERIES:
        results = router.search(query, top_k=TOP_K)
        if expected in results:
            hits += 1
        else:
            misses.append((query, expected, results))

    recall = hits / len(GOLDEN_QUERIES)
    assert recall >= MIN_RECALL, (
        f"Router Recall@{TOP_K} = {recall:.0%} ({hits}/{len(GOLDEN_QUERIES)}) "
        f"< {MIN_RECALL:.0%}; misses: {misses}"
    )
