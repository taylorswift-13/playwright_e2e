import pytest
from playwright.sync_api import sync_playwright
from utils.healer import LocatorHealer
import os
import tempfile

class TestLocatorHealer:
    """
    测试定位器自愈功能
    """
    
    @pytest.fixture(scope="class")
    def page(self):
        """
        创建浏览器页面
        """
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("https://example.com")
            yield page
            browser.close()
    
    def test_analyze_failed_locator(self, page):
        """
        测试分析失效定位器
        """
        healer = LocatorHealer(page)
        failed_selector = "css=.non-existent-class"
        analysis = healer.analyze_failed_locator(failed_selector)
        
        assert analysis["original_selector"] == failed_selector
        assert analysis["selector_type"] == "css"
        assert analysis["page_url"] == "https://example.com"
        assert "Example Domain" in analysis["page_title"]
    
    def test_detect_selector_type(self, page):
        """
        测试定位器类型检测
        """
        healer = LocatorHealer(page)
        
        assert healer._detect_selector_type("css=.class") == "css"
        assert healer._detect_selector_type("#id") == "css"
        assert healer._detect_selector_type(".class") == "css"
        assert healer._detect_selector_type("[attr=value]") == "css"
        assert healer._detect_selector_type("//xpath") == "xpath"
        assert healer._detect_selector_type("xpath=//xpath") == "xpath"
        assert healer._detect_selector_type("text=Hello") == "text"
        assert healer._detect_selector_type("role=button") == "role"
        assert healer._detect_selector_type("testid=login-btn") == "testid"
        assert healer._detect_selector_type("unknown") == "unknown"
    
    def test_generate_alternative_locators(self, page):
        """
        测试生成替代定位器
        """
        healer = LocatorHealer(page)
        failed_selector = "css=.non-existent-class"
        alternatives = healer.generate_alternative_locators(failed_selector)
        
        assert isinstance(alternatives, list)
        assert len(alternatives) <= 5  # 最多5个候选
    
    def test_validate_locator(self, page):
        """
        测试验证定位器
        """
        healer = LocatorHealer(page)
        
        # 有效的定位器
        valid_selector = "text=More information"
        assert healer.validate_locator(valid_selector)
        
        # 无效的定位器
        invalid_selector = "css=.non-existent-class"
        assert not healer.validate_locator(invalid_selector, timeout=1000)
    
    def test_heal_locator(self, page):
        """
        测试自愈定位器
        """
        healer = LocatorHealer(page)
        failed_selector = "css=.non-existent-class"
        healed_selector = healer.heal_locator(failed_selector)
        
        # 应该返回一个有效的定位器或None
        if healed_selector:
            assert healer.validate_locator(healed_selector)
    
    def test_update_test_file(self):
        """
        测试更新测试文件
        """
        # 创建临时测试文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write('page.locator("css=.old-class").click()\n')
            f.write('page.get_by_text("Old Text").click()\n')
            temp_file = f.name
        
        try:
            # 使用模拟的page对象
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                healer = LocatorHealer(page)
                
                # 测试更新CSS定位器
                success = healer.update_test_file(temp_file, "css=.old-class", "css=.new-class")
                assert success
                
                # 测试更新文本定位器
                success = healer.update_test_file(temp_file, "Old Text", "New Text")
                assert success
                
                # 验证文件内容已更新
                with open(temp_file, 'r') as f:
                    content = f.read()
                assert 'css=.new-class' in content
                assert 'New Text' in content
                
                browser.close()
        finally:
            # 清理临时文件
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_batch_update_files(self):
        """
        测试批量更新文件
        """
        # 创建临时目录和测试文件
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建测试文件1
            file1 = os.path.join(temp_dir, 'test1.py')
            with open(file1, 'w') as f:
                f.write('page.locator("css=.old-class").click()\n')
            
            # 创建测试文件2
            file2 = os.path.join(temp_dir, 'test2.py')
            with open(file2, 'w') as f:
                f.write('page.locator("css=.old-class").click()\n')
            
            # 使用模拟的page对象
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                healer = LocatorHealer(page)
                
                # 批量更新
                results = healer.batch_update_files(
                    [os.path.join(temp_dir, '*.py')],
                    "css=.old-class",
                    "css=.new-class"
                )
                
                assert len(results) == 2
                assert all(results.values())
                
                # 验证文件内容已更新
                for file_path in [file1, file2]:
                    with open(file_path, 'r') as f:
                        content = f.read()
                    assert 'css=.new-class' in content
                
                browser.close()
    
    def test_trace_functions(self, page):
        """
        测试追踪功能
        """
        healer = LocatorHealer(page)
        
        # 开始追踪
        trace_path = healer.start_tracing("test")
        assert trace_path is not None
        assert healer.trace_enabled
        
        # 停止追踪
        saved_trace_path = healer.stop_tracing()
        assert saved_trace_path == trace_path
        assert not healer.trace_enabled
        
        # 分析追踪
        if os.path.exists(trace_path):
            analysis = healer.analyze_trace(trace_path)
            assert analysis["trace_path"] == trace_path
            assert "suggestions" in analysis
            
            # 清理追踪文件
            os.unlink(trace_path)
    
    def test_get_page_structure(self, page):
        """
        测试获取页面结构
        """
        healer = LocatorHealer(page)
        structure = healer.get_page_structure()
        
        assert "url" in structure
        assert "title" in structure
        assert "elements" in structure
        assert isinstance(structure["elements"], list)

if __name__ == "__main__":
    pytest.main([__file__])