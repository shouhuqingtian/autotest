#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
自动化测试框架主入口
用于启动测试执行、加载配置和生成报告
"""

import os
import sys
import argparse
import time
from datetime import datetime

# 添加项目根目录到系统路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入框架模块
from autotest.core.test_loader import TestLoader
from autotest.core.test_runner import TestRunner
from autotest.reports.report_generator import ReportGenerator
from autotest.utils.config_manager import ConfigManager
from autotest.utils.logger import setup_logger


def parse_arguments():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(description='自动化测试框架')
    parser.add_argument('-c', '--config', default='default.yaml', help='配置文件路径')
    parser.add_argument('-t', '--testcase', help='指定测试用例或测试套件')
    parser.add_argument('-e', '--env', default='test', help='测试环境(dev/test/prod)')
    parser.add_argument('-r', '--report', action='store_true', help='生成测试报告')
    parser.add_argument('-l', '--log-level', default='info', help='日志级别')
    
    return parser.parse_args()


def main():
    """
    主函数
    """
    # 记录开始时间
    start_time = time.time()
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 设置时间戳
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 设置日志
    log_file = os.path.join('logs', f'autotest_{timestamp}.log')
    logger = setup_logger(args.log_level, log_file)
    logger.info('启动自动化测试框架')
    
    try:
        # 加载配置
        config_path = os.path.join('autotest', 'config', args.config)
        config = ConfigManager(config_path)
        logger.info(f'加载配置文件: {config_path}, 环境: {args.env}')
        
        # 加载测试用例
        test_loader = TestLoader(config)
        if args.testcase:
            test_suite = test_loader.load_test(args.testcase)
            logger.info(f'加载指定测试用例: {args.testcase}')
        else:
            test_suite = test_loader.load_all_tests()
            logger.info('加载所有测试用例')
        
        # 执行测试
        runner = TestRunner(config)
        test_results = runner.run(test_suite)
        logger.info(f'测试执行完成，总用例数: {test_results["summary"]["total"]}, '
                  f'通过: {test_results["summary"]["passed"]}, '
                  f'失败: {test_results["summary"]["failed"]}, '
                  f'错误: {test_results["summary"]["error"]}, '
                  f'跳过: {test_results["summary"]["skipped"]}')
        
        # 生成报告
        if args.report:
            # 创建运行信息
            run_info = {
                'timestamp': timestamp,
                'environment': args.env,
                'duration': time.time() - start_time
            }
            
            # 生成报告
            report_generator = ReportGenerator(config)
            report_files = report_generator.generate(test_results, run_info)
            
            if report_files:
                logger.info(f'测试报告已生成: {", ".join(report_files)}')
            else:
                logger.warning('未生成任何测试报告')
        
        # 返回测试结果状态码
        if test_results['summary']['failed'] > 0 or test_results['summary']['error'] > 0:
            return 1
        return 0
        
    except Exception as e:
        logger.error(f'测试执行过程中发生错误: {str(e)}', exc_info=True)
        return 1


if __name__ == '__main__':
    start_time = time.time()
    exit_code = main()
    end_time = time.time()
    print(f'测试执行时间: {end_time - start_time:.2f} 秒')
    sys.exit(exit_code)