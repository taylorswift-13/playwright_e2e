from pages.base_page import BasePage

class LoginPage(BasePage):
    """
    登录页面
    """
    # 定位器
    USERNAME_INPUT = "css=#username"
    PASSWORD_INPUT = "css=#password"
    LOGIN_BUTTON = "css=.login-button"
    ERROR_MESSAGE = "css=.error-message"
    SUCCESS_MESSAGE = "css=.success-message"
    
    def __init__(self, page):
        super().__init__(page)
    
    def navigate(self):
        """
        导航到登录页面
        """
        self.page.goto("https://example.com/login")
        self.wait_for_page_load()
    
    def login(self, username, password):
        """
        执行登录操作
        """
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)
        self.wait_for_page_load()
    
    def get_error_message(self):
        """
        获取错误信息
        """
        return self.get_text(self.ERROR_MESSAGE)
    
    def get_success_message(self):
        """
        获取成功信息
        """
        return self.get_text(self.SUCCESS_MESSAGE)
    
    def is_login_button_visible(self):
        """
        检查登录按钮是否可见
        """
        return self.is_visible(self.LOGIN_BUTTON)
    
    def is_error_message_visible(self):
        """
        检查错误信息是否可见
        """
        return self.is_visible(self.ERROR_MESSAGE)
    
    def is_success_message_visible(self):
        """
        检查成功信息是否可见
        """
        return self.is_visible(self.SUCCESS_MESSAGE)