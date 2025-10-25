"""Setup script for WindRider package."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements
requirements = []
with open('requirements.txt', 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#'):
            requirements.append(line)

setup(
    name="windrider",
    version="1.0",
    author="Abdullah Hasan Dafa",
    author_email="hasandafa@example.com",
    description="RL-based rocket launch optimization for wind compensation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/hasandafa/wind-rider",
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Physics",
    ],
    keywords="reinforcement-learning rocket-science rocketpy optimization trajectory",
    entry_points={
        'console_scripts': [
            'windrider-train=scripts.train:main',
            'windrider-eval=scripts.evaluate:main',
            'windrider-sim=scripts.quick_sim:main',
        ],
    },
    include_package_data=True,
    zip_safe=False,
)