from playwright.sync_api import sync_playwright
from utils.healer import LocatorHealer

def example_usage():
    """
    定位器自愈功能使用示例
    """
    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(headless=False, slow_mo=50)
        page = browser.new_page()
        
        try:
            # 导航到示例页面
            page.goto("https://example.com")
            
            # 创建定位器自愈实例
            healer = LocatorHealer(page)
            
            # 开始追踪
            trace_path = healer.start_tracing("healing_example")
            print(f"\n开始追踪，追踪文件: {trace_path}")
            
            # 模拟一个失效的定位器
            failed_selector = "css=.non-existent-class"
            
            # 分析失效的定位器
            analysis = healer.analyze_failed_locator(failed_selector)
            print("定位器分析结果:")
            print(f"原始定位器: {analysis['original_selector']}")
            print(f"定位器类型: {analysis['selector_type']}")
            print(f"页面URL: {analysis['page_url']}")
            print(f"页面标题: {analysis['page_title']}")
            
            # 生成替代定位器
            alternatives = healer.generate_alternative_locators(failed_selector)
            print("\n生成的替代定位器:")
            for i, alt in enumerate(alternatives, 1):
                print(f"{i}. {alt}")
            
            # 自愈定位器
            healed_selector = healer.heal_locator(failed_selector)
            if healed_selector:
                print(f"\n修复成功! 新的定位器: {healed_selector}")
                
                # 验证新定位器
                if healer.validate_locator(healed_selector):
                    print("新定位器验证通过!")
                else:
                    print("新定位器验证失败!")
            else:
                print("\n修复失败，无法找到有效的替代定位器")
            
            # 获取页面结构
            page_structure = healer.get_page_structure()
            print("\n页面结构分析:")
            print(f"页面URL: {page_structure['url']}")
            print(f"页面标题: {page_structure['title']}")
            print(f"找到的元素数量: {len(page_structure['elements'])}")
            
            # 停止追踪
            trace_path = healer.stop_tracing()
            print(f"\n停止追踪，追踪文件: {trace_path}")
            
            # 分析追踪结果
            trace_analysis = healer.analyze_trace(trace_path)
            print("\n追踪分析结果:")
            print(f"追踪文件: {trace_analysis['trace_path']}")
            print(f"文件大小: {trace_analysis['size']} bytes")
            print("建议:")
            for suggestion in trace_analysis['suggestions']:
                print(f"  - {suggestion}")
            
            # 提示用户可以打开Trace Viewer
            print("\n可以运行以下命令查看详细的追踪信息:")
            print(f"playwright show-trace {trace_path}")
            
        finally:
            browser.close()

def test_healing():
    """
    测试定位器自愈功能
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        try:
            # 导航到测试页面
            page.goto("https://playwright.dev")
            
            healer = LocatorHealer(page)
            
            # 测试1: 失效的CSS定位器
            print("测试1: 失效的CSS定位器")
            failed_css = "css=.this-class-does-not-exist"
            result = healer.heal_locator(failed_css)
            print(f"修复结果: {result}")
            
            # 测试2: 失效的XPath定位器
            print("\n测试2: 失效的XPath定位器")
            failed_xpath = "xpath=//div[@class='non-existent']"
            result = healer.heal_locator(failed_xpath)
            print(f"修复结果: {result}")
            
            # 测试3: 有效的定位器（应该返回None，因为不需要修复）
            print("\n测试3: 有效的定位器")
            valid_selector = "text=Get started"
            result = healer.heal_locator(valid_selector)
            print(f"修复结果: {result}")
            
        finally:
            browser.close()

if __name__ == "__main__":
    print("=== 定位器自愈功能演示 ===")
    print("1. 基本使用示例")
    example_usage()
    print("\n2. 功能测试")
    test_healing()
    print("\n=== 演示完成 ===")