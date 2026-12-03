"""n3diag - fork-local diagnostic framework skeleton for the DJI Goggles N3 work (docs/n3/).

Simulated USB devices and mock responses only. Real hardware is disabled by a runtime flag in this
skeleton (auth.REAL_HARDWARE_ENABLED = False) and no real transport exists; active tests additionally need a per-test approval
record, an environment variable and a command-line flag before a future version could run them.

Not product code: nothing in orchestrator/, eyepiece-pc/ or the launcher imports this package.
AGPL-3.0-or-later.
"""
__version__ = '0.1.0'
