#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
配置管理模块导出
用于保持导入路径兼容性
"""

# 从config模块导入ConfigManager
from autotest.config import ConfigManager

# 导出ConfigManager
__all__ = ['ConfigManager']