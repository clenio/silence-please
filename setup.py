#!/usr/bin/env python3

from setuptools import setup, find_packages
import os

# Read README file
with open("readme.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Get audio files
audio_files = []
audio_dir = "audio"
if os.path.exists(audio_dir):
    audio_files = [f"audio/{f}" for f in os.listdir(audio_dir) if f.endswith('.mp3')]

setup(
    name="silence-please",
    version="1.0.0",
    author="Clenio",
    description="CLI white noise player for concentration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/clenio/silence-please",
    py_modules=["silence-please"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio :: Players",
        "Topic :: Utilities",
    ],
    python_requires=">=3.7",
    install_requires=[
        "pygame>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "silence-please=silence-please:main",
        ],
    },
    data_files=[
        ("share/silence-please/audio", audio_files),
    ],
    include_package_data=True,
)