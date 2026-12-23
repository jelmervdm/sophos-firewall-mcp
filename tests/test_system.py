"""Unit tests for system tools."""

import pytest
from sophos_firewall_mcp.client import SophosResponseError
from sophos_firewall_mcp.tools.system import (
    sophos_get_interface_list,
    sophos_get_service_status,
    sophos_get_system_info,
)


@pytest.mark.asyncio
async def test_sophos_get_system_info(mock_client):
    mock_client.send_request.return_value = {
        "@APIVersion": "2200.1",
        "AdminSettings": {
            "HostnameSettings": {"HostName": "fw-sophos-1"},
        },
    }
    res = await sophos_get_system_info(client=mock_client)
    assert res["APIVersion"] == "2200.1"
    assert res["AdminSettings"]["HostnameSettings"]["HostName"] == "fw-sophos-1"
    assert "Note" in res
    mock_client.send_request.assert_called_once_with("Get", "AdminSettings", None)


@pytest.mark.asyncio
async def test_sophos_get_system_info_unsupported_module(mock_client):
    mock_client.send_request.side_effect = SophosResponseError(
        code="529", message="Input request module is Invalid"
    )
    res = await sophos_get_system_info(client=mock_client)
    assert res["Status"] == "Unsupported XML Module"
    assert "sophos_get_interface_list" in res["Message"]


@pytest.mark.asyncio
async def test_sophos_get_service_status(mock_client):
    mock_client.send_request.return_value = {
        "SystemServices": {
            "DNSServer": {"Action": "Start", "Status": "RUNNING"},
            "IPS": {"Action": "Start", "Status": "RUNNING"},
        }
    }
    res = await sophos_get_service_status(client=mock_client)
    assert res["DNSServer"]["Status"] == "RUNNING"
    assert res["IPS"]["Status"] == "RUNNING"
    mock_client.send_request.assert_called_once_with("Get", "SystemServices", None)


@pytest.mark.asyncio
async def test_sophos_get_interface_list(mock_client):
    mock_client.send_request.return_value = {
        "Interface": {"Name": "Port1", "Zone": "LAN"}
    }
    res = await sophos_get_interface_list(client=mock_client)
    assert res["Name"] == "Port1"
    mock_client.send_request.assert_called_once_with("Get", "Interface", None)
