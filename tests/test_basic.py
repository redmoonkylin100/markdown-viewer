#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基本功能测试文件
"""

import unittest
import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from markdown_viewer.config_manager import config_manager
from markdown_viewer.theme_manager import theme_manager

class TestBasicFunctionality(unittest.TestCase):
    """测试基本功能"""

    def test_config_manager(self):
        """测试配置管理器"""
        # 测试获取配置
        theme = config_manager.get("theme", "light")
        self.assertIsInstance(theme, str)
        
        # 测试设置配置
        config_manager.set("test_key", "test_value")
        self.assertEqual(config_manager.get("test_key"), "test_value")

    def test_theme_manager(self):
        """测试主题管理器"""
        # 测试获取主题列表
        theme_names = theme_manager.get_theme_names()
        self.assertIsInstance(theme_names, list)
        self.assertGreater(len(theme_names), 0)
        
        # 测试获取主题
        light_theme = theme_manager.get_theme("light")
        self.assertIsInstance(light_theme, dict)
        self.assertIn("name", light_theme)

if __name__ == "__main__":
    unittest.main()
