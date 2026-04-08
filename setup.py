#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown Viewer 项目安装配置文件
"""

from setuptools import setup, find_packages
import os

# 读取README.md文件内容作为long_description
with open(os.path.join(os.path.dirname(__file__), 'README.md'), 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name="markdown-viewer",
    version="2.0.0",
    description="一个功能强大的Markdown文件查看器",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="redmoonkylin100",
    author_email="redmoonk@qq.com",
    url="https://github.com/redmoonkylin100",

    packages=find_packages(),
    include_package_data=True,
    package_data={
        '': ['*.ico', '*.png', '*.json'],
    },
    entry_points={
        'console_scripts': [
            'markdown-viewer = markdown_viewer.markdown_viewer:main',
        ],
    },
    install_requires=[
        'markdown',
        'pygments',
        'PyQt6',
        'PyQt6-WebEngine',
        'beautifulsoup4',
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Windows",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Text Processing :: Markup :: Markdown",
    ],
    python_requires='>=3.8',
)
