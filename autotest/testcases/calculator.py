#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
简单计算器模块
用于示例测试
"""


class Calculator:
    """
    简单计算器类
    提供基本的数学运算功能
    """
    
    def add(self, a, b):
        """
        加法运算
        
        Args:
            a: 第一个数
            b: 第二个数
            
        Returns:
            两数之和
        """
        return a + b
    
    def subtract(self, a, b):
        """
        减法运算
        
        Args:
            a: 第一个数
            b: 第二个数
            
        Returns:
            两数之差
        """
        return a - b
    
    def multiply(self, a, b):
        """
        乘法运算
        
        Args:
            a: 第一个数
            b: 第二个数
            
        Returns:
            两数之积
        """
        return a * b
    
    def divide(self, a, b):
        """
        除法运算
        
        Args:
            a: 第一个数
            b: 第二个数
            
        Returns:
            两数之商
            
        Raises:
            ZeroDivisionError: 当除数为0时抛出
        """
        if b == 0:
            raise ZeroDivisionError("除数不能为0")
        return a / b