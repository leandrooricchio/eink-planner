#!/usr/bin/env python3
"""Compatibility shim: `python build_planner.py [options]` == `eink-planner [options]`.

See `python build_planner.py --help`, or run `./run.sh ui` (Windows: `run.bat ui`) for the
graphical interface.
"""
import sys

from planner.cli import main

if __name__ == "__main__":
    sys.exit(main())
