"""
bci_rfsn_bridge.py

Dual-Channel Interface Bridge between the Boreal Neuro-Core (Hardware ASIC)
and the RFSN Commander (Software Agent).

This script listens to the hardware simulated digital pins (represented here
as stdout triggers from the Boreal Icarus simulation) and routes them as
direct deterministic commands into the RFSN CLI entrypoint.

Triggers:
- 0001: RFSN Commander "Next" / "Accept"
- 0010: RFSN Commander "Previous" / "Reject"
- 0100: RFSN Commander "Execute Mode"
- 1000: RFSN Commander "Emergency Halt"
"""

import sys
import subprocess
import time
import argparse
import asyncio

# Hard-coded CLI path assuming standard deployment location
RFSN_CLI_BASE = "python3.11 -m rfsn_controller.cli"


class BorealBridge:
    def __init__(self, rfsn_path):
        self.rfsn_path = rfsn_path
        self.trigger_map = {
            "0001": [
                "--repo",
                '"/Users/dawsonblock/Desktop/boreal bci 2/boreal_rfsn_bridge/dummy_repo"',
                "--feature-mode",
                "--feature-description",
                "BCI_HW_ACCEPT",
                "--dry-run",
            ],
            "0010": [
                "--repo",
                '"/Users/dawsonblock/Desktop/boreal bci 2/boreal_rfsn_bridge/dummy_repo"',
                "--feature-mode",
                "--feature-description",
                "BCI_HW_REJECT",
                "--dry-run",
            ],
            "0100": [
                "--repo",
                '"/Users/dawsonblock/Desktop/boreal bci 2/boreal_rfsn_bridge/dummy_repo"',
                "--feature-mode",
                "--feature-description",
                "BCI_HW_EXECUTE",
                "--dry-run",
            ],
            "1000": [
                "--repo",
                '"/Users/dawsonblock/Desktop/boreal bci 2/boreal_rfsn_bridge/dummy_repo"',
                "--feature-mode",
                "--feature-description",
                "BCI_HW_HALT",
                "--dry-run",
            ],
        }
        print(f"[*] Boreal Bridge Initialized. Monitoring Hardware Triggers...")

    def parse_trigger(self, trigger_bin):
        """Maps an incoming 4-bit hardware trigger to an RFSN action list"""
        if trigger_bin in self.trigger_map:
            print(f"[+] Detected Intent Trigger: {trigger_bin}")
            return self.trigger_map[trigger_bin]
        return None

    def execute_rfsn_command(self, cmd_args):
        """Forks a shell process to execute the RFSN Commander with BCI arguments"""
        full_command = f"cd {self.rfsn_path} && {RFSN_CLI_BASE} {' '.join(cmd_args)}"
        print(f"[!] Executing RFSN Action: {full_command}")

        try:
            # We use a blocking call to ensure the RFSN agent processes the intent
            # before we pipe another one, simulating the "cooldown" phase on the software side.
            result = subprocess.run(
                full_command, shell=True, capture_output=True, text=True
            )
            print(f"RFSN Response:\n{result.stdout}")
            if result.stderr:
                print(f"RFSN Errors:\n{result.stderr}")

        except Exception as e:
            print(f"[*] Error executing RFSN command: {e}")

    def listen_loop(self):
        """
        Simulation Loop:
        In a real ASIC deployment, this would be an interrupt handler on GPIO pins.
        Here we will emulate it by reading standard input line by line from the
        Verilog testbench pipe.
        """
        print("[*] Waiting for Boreal Hardware Pulses...")
        while True:
            line = sys.stdin.readline()
            if not line:
                break  # EOF

            # Print the line so we can still see the Boreal console output
            print(f"HW: {line.strip()}")

            # Look for our specific Verilog `tb_boreal_cursor_controller` trigger printout
            # Example: "[PULSE CAUGHT] Symbol Trigger Fired: 0001 at time 15425000"
            if "[PULSE CAUGHT] Symbol Trigger Fired:" in line:
                # Extract simply the 4-bit binary string
                parts = line.split("Fired: ")
                if len(parts) > 1:
                    trigger_bin = parts[1].split()[0]  # Grab "0001"

                    rfsn_args = self.parse_trigger(trigger_bin)
                    if rfsn_args:
                        # Yield execution to the RFSN Commander
                        self.execute_rfsn_command(rfsn_args)


def main():
    parser = argparse.ArgumentParser(description="Boreal Neuro-Core to RFSN Bridge")
    parser.add_argument(
        "--rfsn-path",
        type=str,
        required=True,
        help="Absolute path to the RFSN controller repository",
    )
    args = parser.parse_args()

    bridge = BorealBridge(args.rfsn_path)

    try:
        bridge.listen_loop()
    except KeyboardInterrupt:
        print("\n[*] Shutting down BCI Bridge.")


if __name__ == "__main__":
    main()
