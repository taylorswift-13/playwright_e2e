from playwright.sync_api import Page, Locator, TimeoutError
from utils.healer import LocatorHealer
from typing import Optional, Dict, Any

class BasePage:
    """
    页面对象基类，集成定位器自愈功能
    """
    def __init__(self, page: Page):
        self.page = page
        self.healer = LocatorHealer(page)
    
    def navigate(self, url: str):
        """
        导航到指定URL
        """
        self.page.goto(url)
    
    def wait_for_page_load(self):
        """
        等待页面加载完成
        """
        self.page.wait_for_load_state("networkidle")
    
    def get_locator(self, selector: str, timeout: int = 30000) -> Locator:
        """
        获取定位器，支持自动修复
        """
        try:
            locator = self.page.locator(selector)
            locator.wait_for(timeout=timeout)
            return locator
        except TimeoutError:
            # 尝试自愈定位器
            healed_selector = self.healer.heal_locator(selector)
            if healed_selector:
                print(f"定位器已修复: {selector} -> {healed_selector}")
                locator = self.page.locator(healed_selector)
                locator.wait_for(timeout=timeout)
                return locator
            else:
                raise
    
    def click(self, selector: str, **kwargs):
        """
        点击元素，支持自动修复定位器
        """
        locator = self.get_locator(selector)
        locator.click(**kwargs)
    
    def fill(self, selector: str, value: str, **kwargs):
        """
        填充输入框，支持自动修复定位器
        """
        locator = self.get_locator(selector)
        locator.fill(value, **kwargs)
    
    def get_text(self, selector: str) -> str:
        """
        获取元素文本，支持自动修复定位器
        """
        locator = self.get_locator(selector)
        return locator.inner_text()
    
    def is_visible(self, selector: str) -> bool:
        """
        检查元素是否可见，支持自动修复定位器
        """
        try:
            locator = self.get_locator(selector)
            return locator.is_visible()
        except:
            return False
    
    def is_enabled(self, selector: str) -> bool:
        """
        检查元素是否可用，支持自动修复定位器
        """
        try:
            locator = self.get_locator(selector)
            return locator.is_enabled()
        except:
            return False
    
    def wait_for_selector(self, selector: str, timeout: int = 30000):
        """
        等待选择器出现，支持自动修复定位器
        """
        try:
            self.page.wait_for_selector(selector, timeout=timeout)
        except TimeoutError:
            # 尝试自愈定位器
            healed_selector = self.healer.heal_locator(selector)
            if healed_selector:
                print(f"定位器已修复: {selector} -> {healed_selector}")
                self.page.wait_for_selector(healed_selector, timeout=timeout)
            else:
                raise
    
    def take_screenshot(self, path: str):
        """
        截取页面截图
        """
        self.page.screenshot(path=path)
    
    def get_page_title(self) -> str:
        """
        获取页面标题
        """
        return self.page.title()
    
    def get_page_url(self) -> str:
        """
        获取页面URL
        """
        return self.page.url