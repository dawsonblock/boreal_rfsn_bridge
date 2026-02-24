<div align="center">
  
# Boreal &harr; RFSN Hardware Bridge

**The Direct Neural-to-Agent Translation Layer**

[![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Integrates With](https://img.shields.io/badge/Integrates_With-RFSN_v7.0-purple.svg)]()
[![Hardware](https://img.shields.io/badge/Hardware-Boreal_NeuroCore_v2.5-darkgreen.svg)]()

</div>

---

## 🧠 Overview

`boreal_rfsn_bridge` is the dedicated deterministic interface layer connecting the **Boreal Neuro-Core v2.5** ASIC/FPGA hardware pipeline to the **RFSN Commander** software autonomy stack.

It listens natively to hardware-simulated digital interrupts (the 4-bit `symbol_trigger` bus emitted by the Boreal Symbolic Mapper) and seamlessly pipelines them into `rfsn_controller.cli` commands without blocking hardware clock ticks.

## ⚙️ Architecture

The bridge script `bci_rfsn_bridge.py` acts as a zero-latency translation layer:

1. **Hardware Ingestion**: Pipes raw STDOUT strings from Verilog simulators (like Icarus Verilog `vvp`) directly into the Python event loop.
2. **Pulse Detection**: Specifically scans for the internal testbench tag `[PULSE CAUGHT] Symbol Trigger Fired: {4-bit ID}`.
3. **Subprocess Instantiation**: Forks a detached shell process to execute the autonomous RFSN CLI task.
4. **Dry-Run Safeties**: Automatically appends `--dry-run` and points to a safe scratchpad repository (`dummy_repo`) to ensure the agent executes the intended temporal logic without modifying its own host system recursively or waiting minutes for SWE-bench tests to evaluate a single "thought".

---

## ⚡ Symbolic Trigger Map

The Boreal hardware calculates intent utilizing a complex ML pipeline of CSP arrays, Kalman Filters, and LMS adaptive decoding. The output is a deterministic 4-bit register. The bridge maps these raw bits into RFSN Intent Features:

| Boreal HW Bus (`symbol_trigger`) | Intent Meaning | RFSN Invocation Tasks |
| :---: | :--- | :--- |
| `0001` | **Next / Accept** | `--task BCI_HW_ACCEPT` |
| `0010` | **Previous / Reject** | `--task BCI_HW_REJECT` |
| `0100` | **Execute Command** | `--task BCI_HW_EXECUTE` |
| `1000` | **Emergency Halt!** | `--task BCI_HW_HALT` |

---

## 🚀 Execution & Simulation

### Requirements

Ensure you have the core RFSN framework dependencies installed in your Python 3.11 environment alongside the target repository:

```bash
pip install -r requirements.txt
```

### Running the End-to-End Pipeline

To run a complete Boreal EEG mock-simulation and stream the deterministic outputs straight into RFSN:

```bash
# Provide the absolute path to your chosen RFSN framework directory as an argument
vvp ../boreal_neuro_core_v2.4/sim/bridge_tb_test | python3.11 bci_rfsn_bridge.py --rfsn-path /path/to/RFSN_COMBINED_BENCHMARK_READY
```

### Log Output Trace Example

```text
HW: [PULSE CAUGHT] Symbol Trigger Fired: 0001 at time 15425000. Final Cursor: ( 13192, 0)
[+] Detected Intent Trigger: 0001
[!] Executing RFSN Action: cd /Users/.../RFSN_READY && python3.11 -m rfsn_controller.cli ... --feature-description BCI_HW_ACCEPT --dry-run
```
