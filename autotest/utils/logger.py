#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
日志记录模块
负责记录测试执行过程中的日志信息
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from typing import Optional, Dict, Any


class LoggerManager:
    """
    日志管理器
    负责创建和管理日志记录器
    """
    
    # 日志级别映射
    LEVEL_MAP = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }
    
    def __init__(self, config):
        """
        初始化日志管理器
        
        Args:
            config: 配置管理器实例
        """
        self.config = config
        self.loggers = {}
        
        # 获取日志配置
        self.log_level = self.config.get('logging.level', 'INFO')
        self.log_format = self.config.get('logging.format', 
                                         '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        self.log_dir = self.config.get('logging.output_dir', './logs')
        self.log_file = self.config.get('logging.file_name', 'autotest.log')
        
        # 确保日志目录存在
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 创建根日志记录器
        self.root_logger = self._create_logger('autotest')
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        获取指定名称的日志记录器
        
        Args:
            name: 日志记录器名称
            
        Returns:
            日志记录器实例
        """
        if name not in self.loggers:
            self.loggers[name] = self._create_logger(name)
        
        return self.loggers[name]
    
    def _create_logger(self, name: str) -> logging.Logger:
        """
        创建日志记录器
        
        Args:
            name: 日志记录器名称
            
        Returns:
            日志记录器实例
        """
        # 创建日志记录器
        logger = logging.getLogger(name)
        
        # 如果已经有处理器，则不重复添加
        if logger.handlers:
            return logger
        
        # 设置日志级别
        level = self.LEVEL_MAP.get(self.log_level.upper(), logging.INFO)
        logger.setLevel(level)
        
        # 创建格式化器
        formatter = logging.Formatter(self.log_format)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 创建文件处理器
        log_file_path = os.path.join(self.log_dir, self.log_file)
        file_handler = RotatingFileHandler(
            log_file_path,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        return logger


# 全局日志管理器实例
_logger_manager = None


def init_logger(config) -> None:
    """
    初始化日志管理器
    
    Args:
        config: 配置管理器实例
    """
    global _logger_manager
    _logger_manager = LoggerManager(config)


def setup_logger(log_level: str = 'info', log_file: str = None) -> logging.Logger:
    """
    设置日志记录器（兼容函数）
    
    Args:
        log_level: 日志级别
        log_file: 日志文件路径
        
    Returns:
        日志记录器实例
    """
    from autotest.config import ConfigManager
    
    # 创建临时配置
    config = ConfigManager()
    
    # 设置日志级别
    config.set('logging.level', log_level.upper())
    
    # 如果指定了日志文件，则设置日志文件路径
    if log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
            config.set('logging.output_dir', log_dir)
        config.set('logging.file_name', os.path.basename(log_file))
    
    # 初始化日志管理器
    init_logger(config)
    
    # 返回根日志记录器
    return get_logger()


def get_logger(name: str = 'autotest') -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称，默认为'autotest'
        
    Returns:
        日志记录器实例
    """
    if _logger_manager is None:
        raise RuntimeError("日志管理器未初始化，请先调用 init_logger()")
    
    return _logger_manager.get_logger(name)