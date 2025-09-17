#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试用例基类
定义测试用例的基本结构和行为
"""

import inspect
import traceback
from typing import Dict, List, Any, Callable, Optional
from enum import Enum


class TestResult(Enum):
    """
    测试结果枚举
    """
    PASSED = 'passed'
    FAILED = 'failed'
    ERROR = 'error'
    SKIPPED = 'skipped'


class TestCase:
    """
    测试用例基类
    所有测试用例都应继承此类
    """
    
    def __init__(self):
        """
        初始化测试用例
        """
        self.name = self.__class__.__name__
        self.description = self.__doc__ or ''
        self.test_methods = self._discover_test_methods()
        self.setup_method = getattr(self, 'setup', None)
        self.teardown_method = getattr(self, 'teardown', None)
        self.results = {}
    
    def _discover_test_methods(self) -> List[str]:
        """
        发现测试用例中的所有测试方法
        
        Returns:
            测试方法名列表
        """
        test_methods = []
        for name, method in inspect.getmembers(self, predicate=inspect.ismethod):
            if name.startswith('test_'):
                test_methods.append(name)
        return sorted(test_methods)
    
    def filter_test_methods(self, method_names: List[str]) -> None:
        """
        过滤测试方法，只保留指定的方法
        
        Args:
            method_names: 要保留的方法名列表
        """
        self.test_methods = [m for m in self.test_methods if m in method_names]
    
    def run(self) -> Dict[str, Any]:
        """
        运行测试用例中的所有测试方法
        
        Returns:
            测试结果字典
        """
        results = {
            'name': self.name,
            'description': self.description,
            'methods': {},
            'summary': {
                'total': len(self.test_methods),
                'passed': 0,
                'failed': 0,
                'error': 0,
                'skipped': 0
            }
        }
        
        for method_name in self.test_methods:
            method_result = self._run_test_method(method_name)
            results['methods'][method_name] = method_result
            results['summary'][method_result['result'].value] += 1
        
        self.results = results
        return results
    
    def _run_test_method(self, method_name: str) -> Dict[str, Any]:
        """
        运行单个测试方法
        
        Args:
            method_name: 测试方法名
            
        Returns:
            测试方法结果字典
        """
        method = getattr(self, method_name)
        doc = method.__doc__ or ''
        start_time = __import__('time').time()
        
        result = {
            'name': method_name,
            'description': doc,
            'result': TestResult.PASSED,
            'message': '',
            'duration': 0,
            'start_time': start_time,
            'end_time': 0
        }
        
        try:
            # 执行setup方法
            if self.setup_method:
                self.setup_method()
                
            # 执行测试方法
            method()
            
        except AssertionError as e:
            result['result'] = TestResult.FAILED
            result['message'] = str(e) or 'Assertion failed'
            result['traceback'] = traceback.format_exc()
            
        except Exception as e:
            result['result'] = TestResult.ERROR
            result['message'] = f"{type(e).__name__}: {str(e)}"
            result['traceback'] = traceback.format_exc()
            
        finally:
            # 执行teardown方法
            try:
                if self.teardown_method:
                    self.teardown_method()
            except Exception as e:
                # 如果teardown失败且测试已通过，则将结果改为错误
                if result['result'] == TestResult.PASSED:
                    result['result'] = TestResult.ERROR
                    result['message'] = f"Teardown error: {type(e).__name__}: {str(e)}"
                    result['traceback'] = traceback.format_exc()
            
            # 计算执行时间
            end_time = __import__('time').time()
            result['duration'] = end_time - start_time
            result['end_time'] = end_time
        
        return result
    
    def setup(self) -> None:
        """
        测试方法执行前的设置
        可被子类重写
        """
        pass
    
    def teardown(self) -> None:
        """
        测试方法执行后的清理
        可被子类重写
        """
        pass
    
    def skip(self, reason: str = '') -> None:
        """
        跳过当前测试
        
        Args:
            reason: 跳过原因
        """
        raise SkipTest(reason)
    
    def assert_true(self, expr: bool, msg: str = '') -> None:
        """
        断言表达式为True
        
        Args:
            expr: 要检查的表达式
            msg: 断言失败时的消息
        """
        assert expr, msg or f"Expression is not True: {expr}"
    
    def assert_false(self, expr: bool, msg: str = '') -> None:
        """
        断言表达式为False
        
        Args:
            expr: 要检查的表达式
            msg: 断言失败时的消息
        """
        assert not expr, msg or f"Expression is not False: {expr}"
    
    def assert_equal(self, first: Any, second: Any, msg: str = '') -> None:
        """
        断言两个值相等
        
        Args:
            first: 第一个值
            second: 第二个值
            msg: 断言失败时的消息
        """
        assert first == second, msg or f"{first} != {second}"
    
    def assert_not_equal(self, first: Any, second: Any, msg: str = '') -> None:
        """
        断言两个值不相等
        
        Args:
            first: 第一个值
            second: 第二个值
            msg: 断言失败时的消息
        """
        assert first != second, msg or f"{first} == {second}"
    
    def assert_in(self, member: Any, container: Any, msg: str = '') -> None:
        """
        断言成员在容器中
        
        Args:
            member: 成员
            container: 容器
            msg: 断言失败时的消息
        """
        assert member in container, msg or f"{member} not found in {container}"
    
    def assert_not_in(self, member: Any, container: Any, msg: str = '') -> None:
        """
        断言成员不在容器中
        
        Args:
            member: 成员
            container: 容器
            msg: 断言失败时的消息
        """
        assert member not in container, msg or f"{member} found in {container}"
    
    def assert_is_none(self, obj: Any, msg: str = '') -> None:
        """
        断言对象为None
        
        Args:
            obj: 要检查的对象
            msg: 断言失败时的消息
        """
        assert obj is None, msg or f"{obj} is not None"
    
    def assert_is_not_none(self, obj: Any, msg: str = '') -> None:
        """
        断言对象不为None
        
        Args:
            obj: 要检查的对象
            msg: 断言失败时的消息
        """
        assert obj is not None, msg or "Object is None"
    
    def assert_raises(self, exception_class, callable_obj=None, *args, **kwargs):
        """
        断言调用可调用对象时会引发指定异常
        
        Args:
            exception_class: 预期的异常类
            callable_obj: 可调用对象
            *args: 传递给可调用对象的位置参数
            **kwargs: 传递给可调用对象的关键字参数
            
        Returns:
            上下文管理器或None
        """
        context = _AssertRaisesContext(exception_class, self)
        if callable_obj is None:
            return context
        with context:
            callable_obj(*args, **kwargs)


class SkipTest(Exception):
    """
    跳过测试的异常
    """
    pass


class _AssertRaisesContext:
    """
    断言引发异常的上下文管理器
    """
    def __init__(self, expected, test_case):
        self.expected = expected
        self.test_case = test_case
        self.exception = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_value, tb):
        if exc_type is None:
            try:
                exc_name = self.expected.__name__
            except AttributeError:
                exc_name = str(self.expected)
            raise AssertionError(f"{exc_name} not raised")
        if not issubclass(exc_type, self.expected):
            return False
        self.exception = exc_value
        return True


class TestSuite:
    """
    测试套件
    包含多个测试用例
    """
    
    def __init__(self, name: str):
        """
        初始化测试套件
        
        Args:
            name: 测试套件名称
        """
        self.name = name
        self.test_cases = []
    
    def add_test_case(self, test_case: TestCase) -> None:
        """
        添加测试用例到套件
        
        Args:
            test_case: 测试用例实例
        """
        self.test_cases.append(test_case)
    
    def run(self) -> Dict[str, Any]:
        """
        运行测试套件中的所有测试用例
        
        Returns:
            测试结果字典
        """
        results = {
            'name': self.name,
            'test_cases': [],
            'summary': {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'error': 0,
                'skipped': 0
            }
        }
        
        for test_case in self.test_cases:
            test_result = test_case.run()
            results['test_cases'].append(test_result)
            
            # 更新汇总信息
            results['summary']['total'] += test_result['summary']['total']
            results['summary']['passed'] += test_result['summary']['passed']
            results['summary']['failed'] += test_result['summary']['failed']
            results['summary']['error'] += test_result['summary']['error']
            results['summary']['skipped'] += test_result['summary']['skipped']
        
        return results