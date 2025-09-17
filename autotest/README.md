# 自动化测试框架

一个简单而强大的Python自动化测试框架，支持并行测试执行、多种报告格式和灵活的配置管理。

## 功能特点

- **模块化设计**：核心功能分离，易于扩展和维护
- **并行测试**：支持多线程并行执行测试用例
- **多种报告格式**：支持HTML和JSON格式的测试报告
- **灵活配置**：支持YAML和JSON格式的配置文件
- **完善的日志**：详细的日志记录，便于问题排查
- **断言机制**：丰富的断言方法，支持各种测试场景

## 目录结构

```
autotest/
├── __init__.py          # 框架初始化文件
├── run.py               # 框架主入口
├── core/                # 核心模块
│   ├── __init__.py
│   ├── test_case.py     # 测试用例基类
│   ├── test_loader.py   # 测试用例加载器
│   └── test_runner.py   # 测试执行引擎
├── config/              # 配置管理
│   ├── __init__.py
│   └── default_config.yaml  # 默认配置
├── reports/             # 报告生成
│   ├── __init__.py
│   ├── report_generator.py  # 报告生成器
│   ├── html_reporter.py     # HTML报告生成器
│   └── json_reporter.py     # JSON报告生成器
├── utils/               # 工具模块
│   ├── __init__.py
│   └── logger.py        # 日志工具
├── testcases/           # 测试用例示例
│   ├── __init__.py
│   ├── calculator.py         # 被测试的计算器模块
│   ├── test_calculator.py    # 计算器测试用例
│   ├── config.yaml           # 测试配置
│   └── run_calculator_test.py  # 测试运行脚本
├── logs/                # 日志输出目录
└── README.md           # 说明文档
```

## 快速开始

### 安装依赖

```bash
pip install pyyaml
```

### 创建测试用例

创建一个继承自`TestCase`的测试类：

```python
from autotest.core.test_case import TestCase

class MyTest(TestCase):
    def setup(self):
        # 测试前准备
        pass
        
    def teardown(self):
        # 测试后清理
        pass
        
    def test_something(self):
        # 测试方法必须以test_开头
        result = 1 + 1
        self.assert_equal(result, 2, "1+1应该等于2")
```

### 运行测试

```python
from autotest.config import ConfigManager
from autotest.utils import init_logger, get_logger
from autotest.core.test_loader import TestLoader
from autotest.core.test_case import TestSuite
from autotest.core.test_runner import TestRunner, ConsoleReporter
from autotest.reports.report_generator import ReportGenerator

# 加载配置
config = ConfigManager('config.yaml')

# 初始化日志
init_logger(config)

# 加载测试用例
loader = TestLoader()
test_cases = loader.load_from_file('test_file.py')

# 创建测试套件
test_suite = TestSuite("测试套件名称")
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
```

### 配置文件示例

```yaml
# 运行器配置
runner:
  parallel: true  # 是否并行执行测试
  max_workers: 5   # 最大工作线程数
  timeout: 300     # 测试超时时间（秒）

# 报告配置
report:
  output_dir: ./reports  # 报告输出目录
  formats:              # 报告格式
    - html
    - json
  title: 自动化测试报告  # 报告标题

# 日志配置
logging:
  level: INFO     # 日志级别
  output_dir: ./logs  # 日志输出目录
  file_name: autotest.log  # 日志文件名

# 测试用例配置
testcase:
  dir: ./testcases  # 测试用例目录
  pattern: test_*.py  # 测试用例文件匹配模式
```

## 断言方法

框架提供了多种断言方法：

- `assert_equal(actual, expected, message=None)` - 断言两个值相等
- `assert_not_equal(actual, expected, message=None)` - 断言两个值不相等
- `assert_true(expr, message=None)` - 断言表达式为True
- `assert_false(expr, message=None)` - 断言表达式为False
- `assert_is_none(obj, message=None)` - 断言对象为None
- `assert_is_not_none(obj, message=None)` - 断言对象不为None
- `assert_in(member, container, message=None)` - 断言成员在容器中
- `assert_not_in(member, container, message=None)` - 断言成员不在容器中
- `assert_raises(exception_class, callable=None, *args, **kwargs)` - 断言调用引发指定异常

## 示例

查看`testcases`目录中的示例，了解如何使用框架进行测试。

## 扩展

### 添加新的报告格式

1. 创建一个继承自`Reporter`的新类
2. 实现`generate`方法
3. 在`ReportGenerator`中注册新的报告生成器

```python
from autotest.reports.report_generator import Reporter

class MyReporter(Reporter):
    def generate(self, test_results, run_info, output_dir, title):
        # 实现报告生成逻辑
        pass

# 注册报告生成器
report_generator.register_reporter('my_format', MyReporter)
```

### 添加测试监听器

创建一个继承自`TestListener`的新类，并实现相应的事件处理方法：

```python
from autotest.core.test_runner import TestListener

class MyListener(TestListener):
    def on_start(self, test_suite):
        # 测试开始事件
        pass
        
    def on_finish(self, results):
        # 测试结束事件
        pass
        
    def on_test_case_start(self, test_case):
        # 测试用例开始事件
        pass
        
    def on_test_case_finish(self, test_case, result):
        # 测试用例结束事件
        pass

# 添加监听器
runner.add_listener(MyListener())
```

## 许可证

MIT