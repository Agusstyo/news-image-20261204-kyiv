#!/usr/bin/env python3
"""Entry point for the 4 December 2026 front page (v7).

Runs the v7 composer, which renders entry.png (1024x1024) into
MAKEFUN_OUTPUT_DIR when set, otherwise next to this file.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

if __name__ == "__main__":
    runpy.run_path(os.path.join(HERE, "compose_v7.py"), run_name="__main__")
