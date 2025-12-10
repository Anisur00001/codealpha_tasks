"""
Setup script for Language Translation Tool
"""

from setuptools import setup, find_packages

setup(
    name="language-translator",
    version="1.0.0",
    description="A Python-based language translation tool with GUI",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "googletrans==4.0.0-rc1",
        "pyperclip==1.8.2",
        "pyttsx3==2.90",
        "pytest==7.4.3",
        "hypothesis==6.92.1",
        "python-dotenv==1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "translator=main:main",
        ],
    },
)
