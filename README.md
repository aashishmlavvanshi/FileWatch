# File Integrity Hash Monitor

## Legal and Ethical Notice

> **Important:** Scanning or attacking systems you do not own or have written permission to test is illegal, and this tool only monitors your own test folder.

This project is strictly for local, authorized file-integrity learning and testing inside your own `test_folder` directory.

## Overview

`hash_monitor.py` computes SHA-256 cryptographic hashes for every file in `test_folder/` by reading files in chunks. It also handles missing or unreadable files gracefully without crashing.

## Project Structure

- `hash_monitor.py` — Implements `hash_file(path)` and prints the SHA-256 hash of every file in `test_folder/`.
- `test_folder/` — Local directory containing sample text files for integrity checks.
- `test_hash_monitor.py` — Automated unit tests covering chunked hashing, deterministic runs, single-character change detection, and error handling.

## Usage

Hash all files in `test_folder/`:

```bash
python hash_monitor.py
```

Compare against a baseline or specify another local test directory:

```bash
python hash_monitor.py --folder test_folder --compare
```

Run the automated test suite:

```bash
python -m unittest test_hash_monitor.py -v
```
