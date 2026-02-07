from setuptools import setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="codemetrics",
    version="1.0.0",
    author="ATLAS (Team Brain)",
    author_email="logan@metaphy.dev",
    description="Project Code Health Analyzer - LOC, complexity, comment density, health grades",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/DonkRonk17/CodeMetrics",
    py_modules=["codemetrics"],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Testing",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "codemetrics=codemetrics:main",
        ],
    },
)
