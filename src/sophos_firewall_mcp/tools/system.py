"""System information and status tools for Sophos Firewall."""

from typing import Any, Dict, List, Union, cast
from sophos_firewall_mcp.client import SophosFirewallClient, SophosResponseError


async def sophos_get_system_info(
    client: Any = None,
) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """Retrieve available Sophos Firewall system metadata (API version, hostname, and AdminSettings).

    Use when inspecting appliance hostname, XML API version, and WebAdmin/login settings.
    Note: The Sophos SFOS XML API does not expose a SystemInformation module for hardware model,
    serial number, firmware build, or uptime.

    Args:
        client: Optional SophosFirewallClient instance.

    Returns:
        Dictionary containing APIVersion, AdminSettings, and SFOS XML API limitation notes.
    """
    close_client = False
    if client is None:
        client = SophosFirewallClient()
        close_client = True

    try:
        res = await client.send_request("Get", "AdminSettings", None)
        admin_settings = res.get("AdminSettings", res)
        result: Dict[str, Any] = {
            "APIVersion": res.get("@APIVersion"),
            "AdminSettings": admin_settings,
            "Note": (
                "Sophos SFOS XML API does not provide a SystemInformation entity for hardware "
                "model, serial number, firmware version, or uptime. Use sophos_get_interface_list "
                "or sophos_get_service_status for network and daemon status."
            ),
        }
        return result
    except SophosResponseError as err:
        if getattr(err, "code", None) == "529" or "invalid" in str(err).lower():
            return {
                "Status": "Unsupported XML Module",
                "Message": (
                    "Sophos SFOS XML API does not support querying system info directly on this "
                    "appliance. Use object-specific API tools (such as sophos_get_interface_list "
                    "or sophos_get_service_status)."
                ),
                "Error": str(err),
            }
        raise
    finally:
        if close_client:
            await client.close()


async def sophos_get_service_status(
    client: Any = None,
) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """Retrieve current operational status of system services (DNS, DHCP, IPS, WebProxy, AntiVirus, WAF).

    Use when monitoring background service health or diagnosing firewall subsystem failures.

    Args:
        client: Optional SophosFirewallClient instance.

    Returns:
        Operational status details of core firewall system services.
    """
    close_client = False
    if client is None:
        client = SophosFirewallClient()
        close_client = True

    try:
        res = await client.get_tag("SystemServices")
        return cast(Union[Dict[str, Any], List[Dict[str, Any]]], res)
    finally:
        if close_client:
            await client.close()


async def sophos_get_interface_list(
    client: Any = None,
) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """List network interfaces with configuration, IP addresses, network zones, and link state.

    Use when inspecting physical or virtual interface configurations, subnets, and link states.

    Args:
        client: Optional SophosFirewallClient instance.

    Returns:
        List or dict of network interface configurations.
    """
    close_client = False
    if client is None:
        client = SophosFirewallClient()
        close_client = True

    try:
        res = await client.get_tag("Interface")
        return cast(Union[Dict[str, Any], List[Dict[str, Any]]], res)
    finally:
        if close_client:
            await client.close()
