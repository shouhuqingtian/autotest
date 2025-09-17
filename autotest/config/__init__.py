#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
配置管理模块
负责加载和管理框架配置
"""

import os
import json
import yaml
from typing import Dict, Any, Optional, Union


class ConfigManager:
    """
    配置管理器
    负责加载和管理框架配置
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径，如果为None，则使用默认配置
        """
        self.config_data = {}
        self.config_path = config_path
        
        # 加载默认配置
        self._load_default_config()
        
        # 如果指定了配置文件，则加载配置文件
        if config_path and os.path.exists(config_path):
            self._load_config_file(config_path)
    
    def _load_default_config(self) -> None:
        """
        加载默认配置
        """
        self.config_data = {
            # 运行器配置
            'runner': {
                'parallel': False,  # 是否并行执行测试
                'max_workers': 5,   # 最大工作线程数
                'timeout': 300,     # 测试超时时间（秒）
            },
            # 报告配置
            'report': {
                'output_dir': './reports',  # 报告输出目录
                'formats': ['html', 'json'],  # 报告格式
                'title': '自动化测试报告',     # 报告标题
            },
            # 日志配置
            'logging': {
                'level': 'INFO',     # 日志级别
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',  # 日志格式
                'output_dir': './logs',  # 日志输出目录
                'file_name': 'autotest.log',  # 日志文件名
            },
            # 测试用例配置
            'testcase': {
                'dir': './testcases',  # 测试用例目录
                'pattern': 'test_*.py',  # 测试用例文件匹配模式
            },
        }
    
    def _load_config_file(self, config_path: str) -> None:
        """
        加载配置文件
        
        Args:
            config_path: 配置文件路径
        """
        file_ext = os.path.splitext(config_path)[1].lower()
        
        try:
            if file_ext == '.json':
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
            elif file_ext in ['.yaml', '.yml']:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
            else:
                raise ValueError(f"不支持的配置文件格式: {file_ext}")
            
            # 递归更新配置
            self._update_config(self.config_data, user_config)
            
        except Exception as e:
            print(f"加载配置文件 {config_path} 失败: {str(e)}")
    
    def _update_config(self, config: Dict[str, Any], update: Dict[str, Any]) -> None:
        """
        递归更新配置
        
        Args:
            config: 原配置字典
            update: 更新配置字典
        """
        for key, value in update.items():
            if key in config and isinstance(config[key], dict) and isinstance(value, dict):
                self._update_config(config[key], value)
            else:
                config[key] = value
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key_path: 配置项路径，使用点号分隔，如 'runner.parallel'
            default: 默认值，如果配置项不存在，则返回默认值
            
        Returns:
            配置项值
        """
        keys = key_path.split('.')
        value = self.config_data
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path: str, value: Any) -> None:
        """
        设置配置项
        
        Args:
            key_path: 配置项路径，使用点号分隔，如 'runner.parallel'
            value: 配置项值
        """
        keys = key_path.split('.')
        config = self.config_data
        
        # 遍历路径中的所有键，除了最后一个
        for key in keys[:-1]:
            if key not in config or not isinstance(config[key], dict):
                config[key] = {}
            config = config[key]
        
        # 设置最后一个键的值
        config[keys[-1]] = value
    
    def save(self, config_path: Optional[str] = None) -> None:
        """
        保存配置到文件
        
        Args:
            config_path: 配置文件路径，如果为None，则使用初始化时指定的路径
        """
        if config_path is None:
            config_path = self.config_path
        
        if not config_path:
            raise ValueError("未指定配置文件路径")
        
        # 确保目录存在
        os.makedirs(os.path.dirname(os.path.abspath(config_path)), exist_ok=True)
        
        file_ext = os.path.splitext(config_path)[1].lower()
        
        try:
            if file_ext == '.json':
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(self.config_data, f, indent=4, ensure_ascii=False)
            elif file_ext in ['.yaml', '.yml']:
                with open(config_path, 'w', encoding='utf-8') as f:
                    yaml.dump(self.config_data, f, default_flow_style=False, allow_unicode=True)
            else:
                raise ValueError(f"不支持的配置文件格式: {file_ext}")
            
            print(f"配置已保存到 {config_path}")
            
        except Exception as e:
            print(f"保存配置文件 {config_path} 失败: {str(e)}")
    
    def to_dict(self) -> Dict[str, Any]:
        """
        将配置转换为字典
        
        Returns:
            配置字典
        """
        return self.config_data.copy()