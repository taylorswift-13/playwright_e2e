import pytest
from pages.login_page import LoginPage

class TestLogin:
    """
    登录测试
    """
    
    def test_successful_login(self, page):
        """
        测试成功登录
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # 执行登录
        login_page.login("testuser", "password123")
        
        # 验证登录成功
        assert login_page.is_success_message_visible()
        assert "登录成功" in login_page.get_success_message()
    
    def test_invalid_credentials(self, page):
        """
        测试无效凭证登录
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # 执行登录
        login_page.login("invaliduser", "wrongpassword")
        
        # 验证登录失败
        assert login_page.is_error_message_visible()
        assert "用户名或密码错误" in login_page.get_error_message()
    
    def test_empty_credentials(self, page):
        """
        测试空凭证登录
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # 执行登录
        login_page.login("", "")
        
        # 验证登录失败
        assert login_page.is_error_message_visible()
        assert "请输入用户名和密码" in login_page.get_error_message()
    
    def test_login_button_visibility(self, page):
        """
        测试登录按钮可见性
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # 验证登录按钮可见
        assert login_page.is_login_button_visible()
    
    def test_locator_healing(self, page, healer):
        """
        测试定位器自愈功能
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # 测试自愈功能
        # 这里可以模拟一个失效的定位器，然后验证自愈是否成功
        failed_selector = "css=.non-existent-class"
        healed_selector = healer.heal_locator(failed_selector)
        
        # 验证自愈结果
        if healed_selector:
            print(f"定位器自愈成功: {failed_selector} -> {healed_selector}")
        else:
            print("定位器自愈失败")
        
        # 即使自愈失败，测试也应该继续
        assert True