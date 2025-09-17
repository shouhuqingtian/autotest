#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试执行引擎
负责执行测试用例并收集结果
"""

import time
import threading
from typing import Dict, List, Any, Union, Optional
from concurrent.futures import ThreadPoolExecutor

from autotest.core.test_case import TestCase, TestSuite


class TestRunner:
    """
    测试执行引擎
    负责执行测试用例并收集结果
    """
    
    def __init__(self, config):
        """
        初始化测试执行引擎
        
        Args:
            config: 配置管理器实例
        """
        self.config = config
        self.parallel = config.get('runner.parallel', False)
        self.max_workers = config.get('runner.max_workers', 5)
        self.timeout = config.get('runner.timeout', 300)  # 默认超时时间，单位秒
        self.listeners = []  # 测试监听器列表
    
    def add_listener(self, listener) -> None:
        """
        添加测试监听器
        
        Args:
            listener: 测试监听器实例
        """
        self.listeners.append(listener)
    
    def run(self, test_suite: TestSuite) -> Dict[str, Any]:
        """
        执行测试套件
        
        Args:
            test_suite: 测试套件实例
            
        Returns:
            测试结果字典
        """
        start_time = time.time()
        
        # 通知监听器测试开始
        self._notify_listeners('on_start', test_suite)
        
        # 根据配置选择执行模式
        if self.parallel and len(test_suite.test_cases) > 1:
            results = self._run_parallel(test_suite)
        else:
            results = test_suite.run()
        
        # 添加执行时间信息
        end_time = time.time()
        results['start_time'] = start_time
        results['end_time'] = end_time
        results['duration'] = end_time - start_time
        
        # 通知监听器测试结束
        self._notify_listeners('on_finish', results)
        
        return results
    
    def _run_parallel(self, test_suite: TestSuite) -> Dict[str, Any]:
        """
        并行执行测试套件中的测试用例
        
        Args:
            test_suite: 测试套件实例
            
        Returns:
            测试结果字典
        """
        results = {
            'name': test_suite.name,
            'test_cases': [],
            'summary': {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'error': 0,
                'skipped': 0
            }
        }
        
        # 使用线程池并行执行测试用例
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有测试用例到线程池
            future_to_test_case = {executor.submit(test_case.run): test_case for test_case in test_suite.test_cases}
            
            # 收集结果
            for future in future_to_test_case:
                test_case = future_to_test_case[future]
                try:
                    # 等待测试用例执行完成，设置超时时间
                    test_result = future.result(timeout=self.timeout)
                    results['test_cases'].append(test_result)
                    
                    # 更新汇总信息
                    results['summary']['total'] += test_result['summary']['total']
                    results['summary']['passed'] += test_result['summary']['passed']
                    results['summary']['failed'] += test_result['summary']['failed']
                    results['summary']['error'] += test_result['summary']['error']
                    results['summary']['skipped'] += test_result['summary']['skipped']
                    
                except Exception as e:
                    # 处理执行过程中的异常
                    error_result = {
                        'name': test_case.name,
                        'description': test_case.description,
                        'methods': {},
                        'summary': {
                            'total': len(test_case.test_methods),
                            'passed': 0,
                            'failed': 0,
                            'error': len(test_case.test_methods),
                            'skipped': 0
                        },
                        'error': str(e)
                    }
                    results['test_cases'].append(error_result)
                    results['summary']['total'] += error_result['summary']['total']
                    results['summary']['error'] += error_result['summary']['error']
        
        return results
    
    def _notify_listeners(self, event: str, data: Any) -> None:
        """
        通知所有监听器
        
        Args:
            event: 事件名称
            data: 事件数据
        """
        for listener in self.listeners:
            if hasattr(listener, event):
                try:
                    getattr(listener, event)(data)
                except Exception as e:
                    print(f"监听器 {listener.__class__.__name__} 处理事件 {event} 时出错: {str(e)}")


class TestListener:
    """
    测试监听器基类
    用于监听测试执行过程中的事件
    """
    
    def on_start(self, test_suite: TestSuite) -> None:
        """
        测试开始事件
        
        Args:
            test_suite: 测试套件实例
        """
        pass
    
    def on_finish(self, results: Dict[str, Any]) -> None:
        """
        测试结束事件
        
        Args:
            results: 测试结果字典
        """
        pass
    
    def on_test_case_start(self, test_case: TestCase) -> None:
        """
        测试用例开始事件
        
        Args:
            test_case: 测试用例实例
        """
        pass
    
    def on_test_case_finish(self, test_case: TestCase, result: Dict[str, Any]) -> None:
        """
        测试用例结束事件
        
        Args:
            test_case: 测试用例实例
            result: 测试用例结果
        """
        pass
    
    def on_test_method_start(self, test_case: TestCase, method_name: str) -> None:
        """
        测试方法开始事件
        
        Args:
            test_case: 测试用例实例
            method_name: 测试方法名
        """
        pass
    
    def on_test_method_finish(self, test_case: TestCase, method_name: str, result: Dict[str, Any]) -> None:
        """
        测试方法结束事件
        
        Args:
            test_case: 测试用例实例
            method_name: 测试方法名
            result: 测试方法结果
        """
        pass


class ConsoleReporter(TestListener):
    """
    控制台报告器
    将测试结果输出到控制台
    """
    
    def on_start(self, test_suite: TestSuite) -> None:
        print(f"\n开始执行测试套件: {test_suite.name}")
        print(f"测试用例数量: {len(test_suite.test_cases)}")
        print("-" * 80)
    
    def on_finish(self, results: Dict[str, Any]) -> None:
        print("\n" + "-" * 80)
        print(f"测试套件: {results['name']} 执行完成")
        print(f"总用例数: {results['summary']['total']}")
        print(f"通过: {results['summary']['passed']}")
        print(f"失败: {results['summary']['failed']}")
        print(f"错误: {results['summary']['error']}")
        print(f"跳过: {results['summary']['skipped']}")
        print(f"执行时间: {results['duration']:.2f} 秒")
        print("-" * 80)
    
    def on_test_case_start(self, test_case: TestCase) -> None:
        print(f"\n执行测试用例: {test_case.name}")
        if test_case.description:
            print(f"描述: {test_case.description}")
    
    def on_test_case_finish(self, test_case: TestCase, result: Dict[str, Any]) -> None:
        print(f"测试用例 {test_case.name} 执行完成")
        print(f"通过: {result['summary']['passed']}, "
              f"失败: {result['summary']['failed']}, "
              f"错误: {result['summary']['error']}, "
              f"跳过: {result['summary']['skipped']}")
    
    def on_test_method_start(self, test_case: TestCase, method_name: str) -> None:
        print(f"  执行测试方法: {method_name}")
    
    def on_test_method_finish(self, test_case: TestCase, method_name: str, result: Dict[str, Any]) -> None:
        status = result['result'].value.upper()
        message = f" - {result['message']}" if result['message'] else ""
        print(f"  {method_name}: {status}{message} ({result['duration']:.3f}s)")