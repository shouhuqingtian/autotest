#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
计算器测试用例
演示如何使用自动化测试框架
"""

from autotest.core.test_case import TestCase
from autotest.testcases.calculator import Calculator


class TestCalculator(TestCase):
    """
    计算器测试用例
    测试计算器类的各项功能
    """
    
    def setup(self):
        """
        测试前准备
        """
        self.calculator = Calculator()
    
    def teardown(self):
        """
        测试后清理
        """
        self.calculator = None
    
    def test_add(self):
        """
        测试加法功能
        """
        # 测试整数加法
        result = self.calculator.add(1, 2)
        self.assert_equal(result, 3, "整数加法测试失败")
        
        # 测试浮点数加法
        result = self.calculator.add(1.5, 2.5)
        self.assert_equal(result, 4.0, "浮点数加法测试失败")
        
        # 测试负数加法
        result = self.calculator.add(-1, -2)
        self.assert_equal(result, -3, "负数加法测试失败")
    
    def test_subtract(self):
        """
        测试减法功能
        """
        # 测试整数减法
        result = self.calculator.subtract(3, 1)
        self.assert_equal(result, 2, "整数减法测试失败")
        
        # 测试浮点数减法
        result = self.calculator.subtract(5.5, 2.5)
        self.assert_equal(result, 3.0, "浮点数减法测试失败")
        
        # 测试负数减法
        result = self.calculator.subtract(-1, -2)
        self.assert_equal(result, 1, "负数减法测试失败")
    
    def test_multiply(self):
        """
        测试乘法功能
        """
        # 测试整数乘法
        result = self.calculator.multiply(2, 3)
        self.assert_equal(result, 6, "整数乘法测试失败")
        
        # 测试浮点数乘法
        result = self.calculator.multiply(2.5, 2)
        self.assert_equal(result, 5.0, "浮点数乘法测试失败")
        
        # 测试负数乘法
        result = self.calculator.multiply(-2, 3)
        self.assert_equal(result, -6, "负数乘法测试失败")
    
    def test_divide(self):
        """
        测试除法功能
        """
        # 测试整数除法
        result = self.calculator.divide(6, 3)
        self.assert_equal(result, 2, "整数除法测试失败")
        
        # 测试浮点数除法
        result = self.calculator.divide(5, 2)
        self.assert_equal(result, 2.5, "浮点数除法测试失败")
        
        # 测试负数除法
        result = self.calculator.divide(-6, 3)
        self.assert_equal(result, -2, "负数除法测试失败")
    
    def test_divide_by_zero(self):
        """
        测试除以零的情况
        """
        # 测试除以零应该抛出异常
        with self.assert_raises(ZeroDivisionError):
            self.calculator.divide(1, 0)