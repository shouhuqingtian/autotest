#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试用例加载器
负责发现、加载和管理测试用例
"""

import os
import sys
import importlib
import inspect
from types import ModuleType
from typing import Dict, List, Any, Union, Optional

from autotest.core.test_case import TestCase, TestSuite


class TestLoader:
    """
    测试用例加载器
    负责发现、加载和解析测试用例
    """
    
    def __init__(self, config):
        """
        初始化测试加载器
        
        Args:
            config: 配置管理器实例
        """
        self.config = config
        self.testcase_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'testcases')
        # 确保测试用例目录存在于Python路径中
        if self.testcase_dir not in sys.path:
            sys.path.insert(0, self.testcase_dir)
    
    def discover_tests(self, directory: Optional[str] = None) -> List[str]:
        """
        发现指定目录下的所有测试用例文件
        
        Args:
            directory: 测试用例目录，默认为框架的testcases目录
            
        Returns:
            测试用例文件路径列表
        """
        if directory is None:
            directory = self.testcase_dir
            
        test_files = []
        
        for root, _, files in os.walk(directory):
            for file in files:
                # 查找所有以test_开头的Python文件
                if file.startswith('test_') and file.endswith('.py'):
                    rel_path = os.path.relpath(os.path.join(root, file), self.testcase_dir)
                    # 转换为模块路径格式
                    module_path = os.path.splitext(rel_path)[0].replace(os.path.sep, '.')
                    test_files.append(module_path)
        
        return test_files
    
    def load_test_module(self, module_path: str) -> ModuleType:
        """
        加载测试模块
        
        Args:
            module_path: 测试模块路径
            
        Returns:
            加载的模块对象
        """
        try:
            return importlib.import_module(module_path)
        except ImportError as e:
            raise ImportError(f"无法导入测试模块 {module_path}: {str(e)}")
    
    def extract_test_cases(self, module: ModuleType) -> List[TestCase]:
        """
        从模块中提取所有测试用例
        
        Args:
            module: 测试模块
            
        Returns:
            测试用例列表
        """
        test_cases = []
        
        # 查找模块中所有继承自TestCase的类
        for name, obj in inspect.getmembers(module):
            if inspect.isclass(obj) and issubclass(obj, TestCase) and obj != TestCase:
                # 实例化测试用例类
                test_case = obj()
                test_cases.append(test_case)
        
        return test_cases
    
    def load_test(self, test_path: str) -> TestSuite:
        """
        加载指定的测试用例或测试套件
        
        Args:
            test_path: 测试路径，可以是模块路径、类名或方法名
            
        Returns:
            测试套件
        """
        parts = test_path.split('.')
        
        # 处理模块路径
        module_path = parts[0]
        if len(parts) > 1 and not parts[0].startswith('test_'):
            # 如果路径有多个部分且第一部分不是以test_开头，则可能是包路径
            for i in range(1, len(parts)):
                if parts[i].startswith('test_'):
                    module_path = '.'.join(parts[:i+1])
                    parts = parts[i+1:]
                    break
                module_path = '.'.join(parts[:i+1])
            parts = parts[i+1:] if i < len(parts) else []
        
        # 加载模块
        module = self.load_test_module(module_path)
        test_cases = self.extract_test_cases(module)
        
        # 如果指定了类名
        if parts and test_cases:
            class_name = parts[0]
            filtered_cases = [tc for tc in test_cases if tc.__class__.__name__ == class_name]
            
            # 如果指定了方法名
            if len(parts) > 1 and filtered_cases:
                method_name = parts[1]
                for tc in filtered_cases:
                    # 只保留指定的测试方法
                    tc.filter_test_methods([method_name])
            
            test_cases = filtered_cases
        
        # 创建测试套件
        test_suite = TestSuite(test_path)
        for test_case in test_cases:
            test_suite.add_test_case(test_case)
        
        return test_suite
    
    def load_all_tests(self) -> TestSuite:
        """
        加载所有发现的测试用例
        
        Returns:
            包含所有测试用例的测试套件
        """
        test_suite = TestSuite('all_tests')
        
        # 发现所有测试文件
        test_files = self.discover_tests()
        
        # 加载每个测试文件
        for test_file in test_files:
            try:
                module = self.load_test_module(test_file)
                test_cases = self.extract_test_cases(module)
                
                # 将测试用例添加到套件中
                for test_case in test_cases:
                    test_suite.add_test_case(test_case)
            except Exception as e:
                print(f"加载测试文件 {test_file} 时出错: {str(e)}")
        
        return test_suite