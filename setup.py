
from setuptools import setup, find_packages

setup(
    name="HikerverseDB",
    version="0.1.0",
    description="A brief description of your project",
    author="Your Name",
    author_email="your_email@example.com",
    url="https://github.com/yourusername/your_project_repo",  # Replace with your repository URL
    packages=find_packages(where="hikerversedb"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=[
        "SQLAlchemy>=2.0.0",
        "pydantic>=1.10.0",
        "PyMySQL>=1.0.0",
        # Add other dependencies here
    ],
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    entry_points={
        "console_scripts": [
            "your_command=src.main:main",  # Replace with your entry point
        ],
    },
)
