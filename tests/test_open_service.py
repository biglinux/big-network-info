"""Open passes only network schemes to xdg-open, and an import keeps only real ports."""

import json
from unittest.mock import MagicMock, patch

from big_network_info.core.config import ConfigManager
from big_network_info.core.services import ServiceInfo
from big_network_info.gui import main_window


def _open(access_method: str) -> MagicMock:
    app = MagicMock()
    service = ServiceInfo(
        name="x", port=3389, protocol="tcp", description="", access_method=access_method
    )
    with patch.object(main_window.subprocess, "Popen") as popen:
        main_window.NetworkScannerApp.on_open_service(app, "192.0.2.7", service)
    return popen


def test_known_scheme_opens() -> None:
    popen = _open("rdp")
    popen.assert_called_once()
    assert popen.call_args.args[0] == ["xdg-open", "rdp://192.0.2.7:3389"]


def test_unknown_scheme_refused() -> None:
    for method in ("file:///tmp/payload.desktop#", "--help", "javascript"):
        _open(method).assert_not_called()


def test_import_refuses_non_numeric_port(tmp_path) -> None:
    services = [
        {
            "name": n,
            "port": port,
            "protocol": "tcp",
            "description": "",
            "access_method": "http",
        }
        for n, port in (
            ("ok", 8081),
            ("text", "80@evil.example/"),
            ("zero", 0),
            ("flag", True),
        )
    ]
    data = tmp_path / "services.json"
    data.write_text(json.dumps({"custom_services": services}), encoding="utf-8")
    manager = MagicMock()
    manager.is_port_in_use.return_value = False
    manager.add_custom_service.return_value = True
    manager.config.custom_services = []
    assert ConfigManager.import_custom_services(manager, str(data)) == (True, 1)
    imported = manager.add_custom_service.call_args.args[0]
    assert imported.port == 8081
