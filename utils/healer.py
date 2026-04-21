from playwright.sync_api import Page, Locator, TimeoutError, BrowserContext
import re
import json
import os
import subprocess
from typing import List, Dict, Optional, Tuple

class LocatorHealer:
    """
    定位器自愈核心类，用于自动修复失效的元素定位
    """
    def __init__(self, page: Page):
        self.page = page
        self.context = page.context
        self.trace_enabled = False
        self.trace_path = None
    
    def analyze_failed_locator(self, failed_selector: str) -> Dict:
        """
        分析失效的定位器
        :param failed_selector: 失效的定位器
        :return: 分析结果
        """
        analysis = {
            "original_selector": failed_selector,
            "selector_type": self._detect_selector_type(failed_selector),
            "page_url": self.page.url,
            "page_title": self.page.title(),
            "suggestions": []
        }
        return analysis
    
    def _detect_selector_type(self, selector: str) -> str:
        """
        检测定位器类型
        """
        if selector.startswith(('//', 'xpath=')):
            return "xpath"
        elif selector.startswith(('css=', '#', '.', '[')):
            return "css"
        elif selector.startswith(('text=', 'text:')):
            return "text"
        elif selector.startswith(('role=', 'get_by_role')):
            return "role"
        elif selector.startswith(('testid=', 'data-testid')):
            return "testid"
        else:
            return "unknown"
    
    def generate_alternative_locators(self, failed_selector: str) -> List[str]:
        """
        生成替代定位器
        :param failed_selector: 失效的定位器
        :return: 候选定位器列表
        """
        alternatives = []
        
        # 分析当前页面的关键元素
        page_content = self.page.content()
        
        # 基于失败的定位器类型生成替代方案
        selector_type = self._detect_selector_type(failed_selector)
        
        if selector_type == "css":
            # 从CSS定位器提取信息
            if failed_selector.startswith('css='):
                css_selector = failed_selector[4:]
            else:
                css_selector = failed_selector
            
            # 尝试基于文本内容生成定位器
            text_locators = self._extract_text_locators(css_selector)
            alternatives.extend(text_locators)
            
            # 尝试基于角色生成定位器
            role_locators = self._extract_role_locators(css_selector)
            alternatives.extend(role_locators)
            
            # 尝试基于data-testid生成定位器
            testid_locators = self._extract_testid_locators(css_selector)
            alternatives.extend(testid_locators)
        
        elif selector_type == "xpath":
            # 从XPath定位器提取信息
            if failed_selector.startswith('xpath='):
                xpath_selector = failed_selector[6:]
            else:
                xpath_selector = failed_selector
            
            # 尝试转换为CSS选择器
            css_locators = self._xpath_to_css(xpath_selector)
            alternatives.extend(css_locators)
            
            # 尝试基于文本内容生成定位器
            text_locators = self._extract_text_from_xpath(xpath_selector)
            alternatives.extend(text_locators)
        
        elif selector_type == "text":
            # 尝试基于CSS和角色生成定位器
            if failed_selector.startswith('text='):
                text_content = failed_selector[5:]
                role_locators = [f"role=button,name={text_content}"]
                alternatives.extend(role_locators)
        
        # 去重并返回
        return list(set(alternatives))[:5]  # 最多返回5个候选
    
    def _extract_text_locators(self, css_selector: str) -> List[str]:
        """
        从CSS选择器提取文本定位器
        """
        try:
            # 尝试获取元素文本
            elements = self.page.locator(css_selector).all()
            for element in elements:
                try:
                    text = element.inner_text().strip()
                    if text:
                        return [f"text={text}"]
                except:
                    pass
        except:
            pass
        return []
    
    def _extract_role_locators(self, css_selector: str) -> List[str]:
        """
        从CSS选择器提取角色定位器
        """
        try:
            elements = self.page.locator(css_selector).all()
            for element in elements:
                try:
                    # 获取元素的role属性
                    role = element.get_attribute('role')
                    if role:
                        text = element.inner_text().strip()
                        if text:
                            return [f"role={role},name={text}"]
                        else:
                            return [f"role={role}"]
                except:
                    pass
        except:
            pass
        return []
    
    def _extract_testid_locators(self, css_selector: str) -> List[str]:
        """
        从CSS选择器提取data-testid定位器
        """
        try:
            elements = self.page.locator(css_selector).all()
            for element in elements:
                try:
                    testid = element.get_attribute('data-testid')
                    if testid:
                        return [f"testid={testid}"]
                except:
                    pass
        except:
            pass
        return []
    
    def _xpath_to_css(self, xpath_selector: str) -> List[str]:
        """
        简单的XPath转CSS选择器
        """
        # 这里实现一个简单的转换
        # 实际项目中可能需要更复杂的转换逻辑
        css_selectors = []
        
        # 处理id选择器
        id_match = re.search(r'@id="([^"]+)"', xpath_selector)
        if id_match:
            css_selectors.append(f"#{id_match.group(1)}")
        
        # 处理class选择器
        class_match = re.search(r'@class="([^"]+)"', xpath_selector)
        if class_match:
            classes = class_match.group(1).split()
            css_selector = "." + ".".join(classes)
            css_selectors.append(css_selector)
        
        return css_selectors
    
    def _extract_text_from_xpath(self, xpath_selector: str) -> List[str]:
        """
        从XPath提取文本内容
        """
        text_match = re.search(r'text\(\)\s*=\s*["\']([^"\']+)["\']', xpath_selector)
        if text_match:
            text = text_match.group(1)
            return [f"text={text}"]
        return []
    
    def validate_locator(self, selector: str, timeout: int = 3000) -> bool:
        """
        验证定位器是否有效
        :param selector: 定位器
        :param timeout: 超时时间（毫秒）
        :return: 是否有效
        """
        try:
            locator = self._create_locator(selector)
            if locator:
                locator.wait_for(timeout=timeout)
                return True
        except TimeoutError:
            pass
        except Exception as e:
            print(f"验证定位器时出错: {e}")
        return False
    
    def _create_locator(self, selector: str) -> Optional[Locator]:
        """
        根据选择器类型创建定位器
        """
        try:
            if selector.startswith('text='):
                text = selector[5:]
                return self.page.get_by_text(text)
            elif selector.startswith('role='):
                parts = selector[5:].split(',name=')
                role = parts[0]
                name = parts[1] if len(parts) > 1 else None
                return self.page.get_by_role(role, name=name)
            elif selector.startswith('testid='):
                testid = selector[7:]
                return self.page.get_by_test_id(testid)
            elif selector.startswith('css='):
                return self.page.locator(selector[4:])
            elif selector.startswith('xpath='):
                return self.page.locator(selector[6:])
            else:
                # 尝试作为CSS选择器
                return self.page.locator(selector)
        except:
            return None
    
    def heal_locator(self, failed_selector: str) -> Optional[str]:
        """
        自愈定位器
        :param failed_selector: 失效的定位器
        :return: 修复后的定位器，失败返回None
        """
        # 生成候选定位器
        alternatives = self.generate_alternative_locators(failed_selector)
        
        # 验证每个候选定位器
        for candidate in alternatives:
            if self.validate_locator(candidate):
                return candidate
        
        return None
    
    def update_test_file(self, test_file_path: str, old_selector: str, new_selector: str) -> bool:
        """
        更新测试文件中的定位器
        :param test_file_path: 测试文件路径
        :param old_selector: 旧的定位器
        :param new_selector: 新的定位器
        :return: 是否更新成功
        """
        try:
            if not os.path.exists(test_file_path):
                return False
            
            with open(test_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 智能替换定位器
            # 识别不同类型的定位器调用模式
            new_content = self._smart_replace_selector(content, old_selector, new_selector)
            
            if new_content != content:
                with open(test_file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                return True
            else:
                return False
        except Exception as e:
            print(f"更新测试文件时出错: {e}")
            return False
    
    def _smart_replace_selector(self, content: str, old_selector: str, new_selector: str) -> str:
        """
        智能替换定位器，支持不同的调用模式
        :param content: 文件内容
        :param old_selector: 旧的定位器
        :param new_selector: 新的定位器
        :return: 替换后的内容
        """
        # 解析新定位器类型
        new_selector_type = self._detect_selector_type(new_selector)
        
        # 提取实际的选择器值
        old_value = self._extract_selector_value(old_selector)
        new_value = self._extract_selector_value(new_selector)
        
        # 处理不同类型的定位器调用
        if new_selector_type == "text":
            # 替换 page.get_by_text() 调用
            pattern = r'get_by_text\s*\(\s*["\']' + re.escape(old_value) + r'["\']\s*\)'
            replacement = f'get_by_text("{new_value}")'
            content = re.sub(pattern, replacement, content)
        
        elif new_selector_type == "role":
            # 解析角色和名称
            parts = new_value.split(',name=')
            role = parts[0]
            name = parts[1] if len(parts) > 1 else None
            
            if name:
                # 替换 page.get_by_role() 调用
                pattern = r'get_by_role\s*\(\s*["\']' + re.escape(role) + r'["\']\s*,\s*name\s*=\s*["\']' + re.escape(old_value) + r'["\']\s*\)'
                replacement = f'get_by_role("{role}", name="{name}")'
                content = re.sub(pattern, replacement, content)
            else:
                # 替换只有角色的调用
                pattern = r'get_by_role\s*\(\s*["\']' + re.escape(old_value) + r'["\']\s*\)'
                replacement = f'get_by_role("{role}")'
                content = re.sub(pattern, replacement, content)
        
        elif new_selector_type == "testid":
            # 替换 page.get_by_test_id() 调用
            pattern = r'get_by_test_id\s*\(\s*["\']' + re.escape(old_value) + r'["\']\s*\)'
            replacement = f'get_by_test_id("{new_value}")'
            content = re.sub(pattern, replacement, content)
        
        # 通用替换：处理 page.locator() 调用
        pattern = r'locator\s*\(\s*["\']' + re.escape(old_selector) + r'["\']\s*\)'
        replacement = f'locator("{new_selector}")'
        content = re.sub(pattern, replacement, content)
        
        # 简单字符串替换作为后备
        if old_selector in content:
            content = content.replace(old_selector, new_selector)
        
        return content
    
    def _extract_selector_value(self, selector: str) -> str:
        """
        提取选择器的实际值
        :param selector: 完整的选择器
        :return: 提取的值
        """
        if selector.startswith('text='):
            return selector[5:]
        elif selector.startswith('role='):
            return selector[5:]
        elif selector.startswith('testid='):
            return selector[7:]
        elif selector.startswith('css='):
            return selector[4:]
        elif selector.startswith('xpath='):
            return selector[6:]
        else:
            return selector
    
    def batch_update_files(self, file_patterns: List[str], old_selector: str, new_selector: str) -> Dict[str, bool]:
        """
        批量更新多个文件中的定位器
        :param file_patterns: 文件模式列表，如 ["tests/**/*.py"]
        :param old_selector: 旧的定位器
        :param new_selector: 新的定位器
        :return: 更新结果字典，键为文件路径，值为是否更新成功
        """
        import glob
        
        results = {}
        
        for pattern in file_patterns:
            files = glob.glob(pattern, recursive=True)
            for file_path in files:
                if os.path.isfile(file_path):
                    success = self.update_test_file(file_path, old_selector, new_selector)
                    results[file_path] = success
        
        return results
    
    def get_page_structure(self) -> Dict:
        """
        获取页面结构信息，用于分析
        """
        structure = {
            "url": self.page.url,
            "title": self.page.title(),
            "elements": []
        }
        
        # 获取页面中的关键元素
        try:
            # 获取所有按钮
            buttons = self.page.locator('button').all()
            for i, button in enumerate(buttons):
                try:
                    text = button.inner_text().strip()
                    role = button.get_attribute('role')
                    testid = button.get_attribute('data-testid')
                    
                    structure["elements"].append({
                        "type": "button",
                        "text": text,
                        "role": role,
                        "testid": testid,
                        "index": i
                    })
                except:
                    pass
            
            # 获取所有链接
            links = self.page.locator('a').all()
            for i, link in enumerate(links):
                try:
                    text = link.inner_text().strip()
                    href = link.get_attribute('href')
                    
                    structure["elements"].append({
                        "type": "link",
                        "text": text,
                        "href": href,
                        "index": i
                    })
                except:
                    pass
        except:
            pass
        
        return structure
    
    def start_tracing(self, name: str = "healing") -> str:
        """
        开始追踪，用于分析定位问题
        :param name: 追踪名称
        :return: 追踪文件路径
        """
        trace_path = f"traces/{name}_{os.getpid()}.zip"
        os.makedirs(os.path.dirname(trace_path), exist_ok=True)
        
        try:
            self.context.tracing.start(
                snapshots=True,
                screenshots=True,
                sources=True
            )
            self.trace_enabled = True
            self.trace_path = trace_path
            return trace_path
        except Exception as e:
            print(f"开始追踪时出错: {e}")
            return None
    
    def stop_tracing(self) -> Optional[str]:
        """
        停止追踪并保存结果
        :return: 追踪文件路径
        """
        if not self.trace_enabled:
            return None
        
        try:
            self.context.tracing.stop(path=self.trace_path)
            self.trace_enabled = False
            return self.trace_path
        except Exception as e:
            print(f"停止追踪时出错: {e}")
            return None
    
    def analyze_trace(self, trace_path: str = None) -> Dict:
        """
        分析追踪结果
        :param trace_path: 追踪文件路径，默认使用当前追踪
        :return: 分析结果
        """
        if trace_path is None:
            trace_path = self.trace_path
        
        if not trace_path or not os.path.exists(trace_path):
            return {"error": "追踪文件不存在"}
        
        # 这里可以添加更复杂的分析逻辑
        # 例如解析trace.zip文件，提取有用信息
        
        analysis = {
            "trace_path": trace_path,
            "size": os.path.getsize(trace_path),
            "suggestions": [
                "查看Trace Viewer中的Action Log，了解操作失败的具体原因",
                "检查Network面板，确认网络请求是否正常",
                "查看Console面板，检查是否有JavaScript错误",
                "分析DOM快照，确认元素状态"
            ]
        }
        
        return analysis
    
    def open_trace_viewer(self, trace_path: str = None) -> bool:
        """
        打开Trace Viewer查看追踪结果
        :param trace_path: 追踪文件路径，默认使用当前追踪
        :return: 是否成功打开
        """
        if trace_path is None:
            trace_path = self.trace_path
        
        if not trace_path or not os.path.exists(trace_path):
            print("追踪文件不存在")
            return False
        
        try:
            # 尝试打开Trace Viewer
            subprocess.run(["playwright", "show-trace", trace_path], check=False)
            return True
        except Exception as e:
            print(f"打开Trace Viewer时出错: {e}")
            return False