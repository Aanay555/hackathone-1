#!/usr/bin/env python3
"""Setup script for textbook-agent package."""

from setuptools import setup, find_packages

setup(
    name="textbook-agent",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
)
