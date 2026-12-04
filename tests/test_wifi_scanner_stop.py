"""WiFiScanner: one scanning worker at a time, and none after a stop."""

import threading

from big_network_info.core.wifi_scanner import WiFiScanner


def test_restart_does_not_revive_a_stuck_worker():
    """Guards: concurrency: a worker still in nmcli when the analyzer was left
    and opened again kept scanning beside the new one."""
    scanner = WiFiScanner()
    release = threading.Event()
    entered = threading.Event()

    def scan():
        if not entered.is_set():
            entered.set()
            release.wait(5)
        return []

    scanner.scan_networks = scan
    scanner.start_scanning()
    entered.wait(5)
    stuck = scanner.scan_thread
    scanner.stop_scanning()  # gives up joining after 2 s: the worker is in nmcli
    scanner.start_scanning()
    release.set()
    stuck.join(5)
    assert not stuck.is_alive()
    scanner.stop_scanning()
    assert not scanner.scan_thread.is_alive()
