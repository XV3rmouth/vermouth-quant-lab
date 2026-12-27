[한국어](README.md) | **English**

# Project Dune — Trading Simulator

Practice simulated trading by replaying historical price charts one day at a time. No real orders are transmitted.

**[⬇ Download Windows ZIP](https://github.com/XV3rmouth/vermouth-quant-lab/raw/refs/heads/main/Applications/Trading_Simulator/Dune-Windows.zip)**

Version: 0.2.0-rc.12 (release candidate) · [SHA-256](Dune-Windows.zip.sha256) · Windows desktop acceptance pending

## Getting started

1. Download and extract the ZIP to a fixed folder.
2. Run `Yahoo-Dataset.cmd` to prepare data for your chosen instruments. Data collection requires Python 3.11 or newer (3.12 recommended), Tkinter and internet access.
3. Run `Dune.cmd` and import the generated .dune file. Replay works offline.

Skip step 2 if you already have a compatible dataset. No actual market prices are bundled in the ZIP.

[Full user guide](Source/README.en.md) · [Quick-start guide (Korean)](Source/START_KO.txt) · [Source code and tests](Source/) · [Verification](Source/VERIFICATION.md)

[Back to Applications](../README.en.md)
