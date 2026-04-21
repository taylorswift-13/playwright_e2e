import pytest
from playwright.sync_api import Page, BrowserContext, Playwright
from utils.healer import LocatorHealer
import os
import shutil

# 确保报告目录存在
os.makedirs('reports', exist_ok=True)
os.makedirs('traces', exist_ok=True)
os.makedirs('screenshots', exist_ok=True)

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """
    配置浏览器上下文
    """
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        "locale": "zh-CN",
        "timezone_id": "Asia/Shanghai",
    }

@pytest.fixture(scope="function")
def page(page):
    """
    增强的page fixture
    """
    # 导航到默认页面（可根据需要修改）
    page.goto("https://example.com")
    yield page

@pytest.fixture(scope="function")
def healer(page):
    """
    定位器自愈fixture
    """
    return LocatorHealer(page)

@pytest.fixture(scope="function")
def page_with_tracing(browser, browser_context_args):
    """
    带追踪功能的page fixture
    """
    context = browser.new_context(**browser_context_args)
    
    # 开始追踪
    trace_name = f"test_{os.getpid()}_{os.urandom(8).hex()}"
    trace_path = f"traces/{trace_name}.zip"
    
    context.tracing.start(
        snapshots=True,
        screenshots=True,
        sources=True
    )
    
    page = context.new_page()
    yield page
    
    # 停止追踪
    try:
        context.tracing.stop(path=trace_path)
    except:
        pass
    
    context.close()

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    自定义测试报告钩子
    """
    outcome = yield
    report = outcome.get_result()
    
    # 记录测试结果
    if report.when == "call" and report.failed:
        # 这里可以添加失败后的处理逻辑
        pass

def pytest_sessionfinish(session, exitstatus):
    """
    测试会话结束时的处理
    """
    # 可以在这里添加测试结束后的清理或汇总逻辑
    pass