#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
计算器测试运行脚本
演示如何使用自动化测试框架运行测试
"""

import os
import sys

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from autotest.config import ConfigManager
from autotest.utils import init_logger, get_logger
from autotest.core.test_loader import TestLoader
from autotest.core.test_case import TestSuite
from autotest.core.test_runner import TestRunner, ConsoleReporter
from autotest.reports.report_generator import ReportGenerator


def main():
    """
    主函数
    运行计算器测试用例
    """
    # 获取当前脚本所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 加载配置
    config_path = os.path.join(current_dir, 'config.yaml')
    config = ConfigManager(config_path)
    
    # 初始化日志
    init_logger(config)
    logger = get_logger('calculator_test')
    
    logger.info("开始运行计算器测试")
    
    try:
        # 创建测试加载器
        loader = TestLoader()
        
        # 加载测试用例
        test_file = os.path.join(current_dir, 'test_calculator.py')
        test_cases = loader.load_from_file(test_file)
        
        # 创建测试套件
        test_suite = TestSuite("计算器测试套件")
        for test_case in test_cases:
            test_suite.add_test_case(test_case)
        
        # 创建测试运行器
        runner = TestRunner(config)
        
        # 添加控制台报告器
        runner.add_listener(ConsoleReporter())
        
        # 运行测试
        results = runner.run(test_suite)
        
        # 生成报告
        report_generator = ReportGenerator(config)
        report_files = report_generator.generate(results, {
            'start_time': results['start_time'],
            'end_time': results['end_time'],
            'duration': results['duration']
        })
        
        logger.info(f"测试完成，报告已生成: {', '.join(report_files)}")
        
        # 返回测试结果状态码
        if results['summary']['failed'] > 0 or results['summary']['error'] > 0:
            return 1
        return 0
        
    except Exception as e:
        logger.error(f"测试过程中出错: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())