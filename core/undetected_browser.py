"""
🔒 Undetected Browser Manager - створює повністю невидимі браузери
"""
import os
import json
import time
import random
import logging
import tempfile
import shutil
from typing import Optional, Dict, Any
import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from core.anti_detection import DeviceFingerprintManager, CookieRandomizer


class UndetectedBrowserManager:
    """Управляє унікальними undetected браузерами для кожного профілю"""
    
    def __init__(self, profile_path: str):
        self.profile_path = profile_path
        self.profile_name = os.path.basename(profile_path)
        self.logger = logging.getLogger(f'UndetectedBrowser_{self.profile_name}')
        
        # Налаштовуємо шляхи
        self.browser_data_dir = os.path.join(profile_path, "browser_data")
        self.temp_profile_dir = None
        self.driver = None
        self.proxy_auth = None
        self.extension_dirs = []  # Список тимчасових папок extension
        
        # Ініціалізуємо fingerprint та cookie managers
        self.fingerprint_manager = DeviceFingerprintManager(profile_path)
        self.cookie_randomizer = CookieRandomizer(profile_path)
        
        # Завантажуємо конфігурацію профілю
        self.config = self._load_profile_config()
        
    def _load_profile_config(self) -> Dict[str, Any]:
        """Завантажує конфігурацію профілю"""
        try:
            config_path = os.path.join(self.profile_path, "config.json")
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"Could not load profile config: {e}")
        return {}

    
    def _create_unique_temp_profile(self) -> str:
        """
        Створює унікальну тимчасову папку для профілю браузера.
        Це забезпечує повну ізоляцію між профілями.
        """
        temp_dir = tempfile.mkdtemp(prefix=f"undetected_{self.profile_name}_")
        
        # Копіюємо існуючі дані профілю якщо є
        if os.path.exists(self.browser_data_dir):
            try:
                # Копіюємо тільки важливі файли, не весь кеш
                important_files = [
                    "Default/Preferences",
                    "Default/Cookies",
                    "Default/Local Storage",
                    "Default/Session Storage"
                ]
                
                for file_pattern in important_files:
                    src_path = os.path.join(self.browser_data_dir, file_pattern)
                    if os.path.exists(src_path):
                        dst_path = os.path.join(temp_dir, file_pattern)
                        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                        if os.path.isdir(src_path):
                            shutil.copytree(src_path, dst_path)
                        else:
                            shutil.copy2(src_path, dst_path)
                            
            except Exception as e:
                self.logger.warning(f"Could not copy profile data: {e}")
        
        self.logger.debug(f"Created temp profile directory: {temp_dir}")
        return temp_dir
    
    def _get_undetected_chrome_options(self) -> Options:
        """
        Налаштовує специфічні опції Chrome для максимальної анти-детекції
        """
        options = Options()
        
        # Базові аргументи для стелс режиму
        stealth_args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-automation",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding",
            "--disable-features=TranslateUI",
            "--disable-ipc-flooding-protection",
            "--exclude-switches=enable-automation",
            "--exclude-switches=enable-logging",
            "--disable-dev-shm-usage",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-web-security",
            "--disable-features=VizDisplayCompositor",
            "--disable-extensions-http-throttling",
            "--aggressive-cache-discard",
            "--disable-hang-monitor",
            "--disable-prompt-on-repost",
            "--disable-sync",
            "--force-color-profile=srgb",
            "--metrics-recording-only",
            "--use-mock-keychain",
            "--disable-component-extensions-with-background-pages",
        ]
        
        for arg in stealth_args:
            options.add_argument(arg)
        
        # Застосовуємо fingerprint
        fingerprint = self.fingerprint_manager.get_current_fingerprint()
        if fingerprint:
            # User agent
            options.add_argument(f"--user-agent={fingerprint.get('user_agent', '')}")
            
            # Розмір вікна
            viewport_width = fingerprint['browser']['screen_width'] + random.randint(-20, 20)
            viewport_height = fingerprint['browser']['screen_height'] + random.randint(-50, 50)
            options.add_argument(f"--window-size={viewport_width},{viewport_height}")
        
        # Налаштовуємо проксі якщо є
        proxy_config = self.config.get("proxy")
        if proxy_config:
            self._configure_proxy(options, proxy_config)
            
            # Якщо проксі з авторизацією, створюємо extension
            if self.proxy_auth:
                proxy_extension_path = self._create_proxy_auth_extension()
                if proxy_extension_path:
                    options.add_extension(proxy_extension_path)
                    self.logger.info(f"Added proxy auth extension: {proxy_extension_path}")
        
        return options
    
    def _configure_proxy(self, options: Options, proxy_string: str):
        """Налаштовує проксі для браузера"""
        try:
            self.logger.info(f"Configuring proxy: {proxy_string}")
            
            # Парсимо проксі у форматі ip:port:login:password
            proxy_parts = proxy_string.split(':')
            
            if len(proxy_parts) >= 2:
                host = proxy_parts[0].strip()
                port = proxy_parts[1].strip()
                
                if len(proxy_parts) >= 4:
                    # Проксі з авторизацією - extension буде все робити
                    username = proxy_parts[2].strip()
                    password = proxy_parts[3].strip()
                    
                    # Записуємо дані для extension
                    self.proxy_auth = {"username": username, "password": password, "host": host, "port": port}
                    
                    self.logger.info(f"Will configure authenticated proxy via extension: {host}:{port}")
                else:
                    # Проксі без авторизації - використовуємо стандартний спосіб
                    options.add_argument(f"--proxy-server=http://{host}:{port}")
                    self.proxy_auth = None
                    self.logger.info(f"Configured proxy: {host}:{port}")
                    
                    # Додаткові налаштування для простого проксі
                    options.add_argument("--proxy-bypass-list=<-loopback>")
                
            else:
                self.logger.warning(f"Invalid proxy format: {proxy_string}")
                
        except Exception as e:
            self.logger.error(f"Error configuring proxy {proxy_string}: {e}")
    
    def _create_proxy_auth_extension(self) -> Optional[str]:
        """Створює Chrome extension для авторизації проксі"""
        try:
            if not self.proxy_auth:
                return None
            
            username = self.proxy_auth["username"]
            password = self.proxy_auth["password"]
            
            # Створюємо тимчасову папку для extension
            extension_dir = tempfile.mkdtemp(prefix="proxy_auth_")
            
            # manifest.json
            manifest = {
                "manifest_version": 2,
                "name": "Proxy Auth",
                "version": "1.0",
                "permissions": [
                    "proxy",
                    "tabs",
                    "unlimitedStorage",
                    "storage",
                    "<all_urls>",
                    "webRequest",
                    "webRequestBlocking"
                ],
                "background": {
                    "scripts": ["background.js"]
                },
                "minimum_chrome_version": "22.0.0"
            }
            
            # background.js
            background_js = f"""
            var config = {{
                mode: "fixed_servers",
                rules: {{
                    singleProxy: {{
                        scheme: "http",
                        host: "{self.proxy_auth["host"]}",
                        port: parseInt("{self.proxy_auth["port"]}")
                    }},
                    bypassList: ["localhost"]
                }}
            }};

            chrome.proxy.settings.set({{value: config, scope: "regular"}}, function() {{}});

            function callbackFn(details) {{
                return {{
                    authCredentials: {{
                        username: "{username}",
                        password: "{password}"
                    }}
                }};
            }}

            chrome.webRequest.onAuthRequired.addListener(
                callbackFn,
                {{urls: ["<all_urls>"]}},
                ['blocking']
            );
            """
            
            # Записуємо файли
            with open(os.path.join(extension_dir, "manifest.json"), 'w') as f:
                json.dump(manifest, f)
            
            with open(os.path.join(extension_dir, "background.js"), 'w') as f:
                f.write(background_js)
            
            self.logger.info(f"Created proxy auth extension at: {extension_dir}")
            self.extension_dirs.append(extension_dir)  # Запам'ятовуємо для очищення
            return extension_dir
            
        except Exception as e:
            self.logger.error(f"Error creating proxy auth extension: {e}")
            return None
    
    def create_undetected_browser(self, headless: bool = False) -> uc.Chrome:
        """Створює повністю унікальний undetected браузер"""
        try:
            # Створюємо унікальну тимчасову папку профілю
            self.temp_profile_dir = self._create_unique_temp_profile()
            
            # Отримуємо опції
            options = self._get_undetected_chrome_options()
            
            # Додаємо user data dir
            options.add_argument(f"--user-data-dir={self.temp_profile_dir}")
            
            # Headless режим якщо потрібно
            if headless:
                options.add_argument("--headless=new")
            
            # Отримуємо правильний ChromeDriver через webdriver-manager
            try:
                driver_path = ChromeDriverManager().install()
                self.logger.info(f"Using ChromeDriver: {driver_path}")
            except Exception as e:
                self.logger.warning(f"Could not get driver from webdriver-manager: {e}, using default")
                driver_path = None
            
            # Створюємо унікальний браузер з автоматичним визначенням версії
            self.driver = uc.Chrome(
                options=options,
                version_main=None,  # Автоматичне визначення версії Chrome
                driver_executable_path=driver_path,  # Використовуємо драйвер від webdriver-manager
                browser_executable_path=None,  # Використовуємо системний Chrome
                user_data_dir=self.temp_profile_dir,
                use_subprocess=True,
                debug=False
            )
            
            # Застосовуємо додаткові fingerprint modifications
            self._apply_advanced_stealth()
            
            # Застосовуємо рандомні кукі та стан
            self._apply_random_cookies_and_state()
            
            # Перевіряємо чи працює проксі
            if self.proxy_auth:
                self.logger.info(f"Proxy authentication handled by extension for {self.profile_name}")
            
            self.logger.info(f"Created undetected browser for {self.profile_name}")
            return self.driver
            
        except Exception as e:
            self.logger.error(f"Error creating undetected browser for {self.profile_name}: {e}")
            return None
    
    def _apply_advanced_stealth(self):
        """Застосовує додаткові stealth модифікації"""
        try:
            # Виконуємо JavaScript для маскування selenium
            stealth_script = """
            // Видаляємо webdriver property
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            // Перевизначаємо plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            
            // Перевизначаємо languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['uk-UA', 'uk', 'en-US', 'en'],
            });
            
            // Маскуємо automation
            window.chrome = {
                runtime: {},
            };
            
            // Перевизначаємо permissions
            Object.defineProperty(navigator, 'permissions', {
                get: () => ({
                    query: () => Promise.resolve({ state: 'granted' }),
                }),
            });
            """
            
            self.driver.execute_script(stealth_script)
            self.logger.debug(f"Applied stealth modifications for {self.profile_name}")
            
        except Exception as e:
            self.logger.warning(f"Error applying stealth modifications: {e}")
    
    def _apply_random_cookies_and_state(self):
        """Застосовує рандомні кукі та стан браузера"""
        try:
            # Застосовуємо кукі через cookie randomizer
            self.cookie_randomizer.apply_random_cookies(self.driver)
            
            # Встановлюємо рандомний viewport
            fingerprint = self.fingerprint_manager.get_current_fingerprint()
            if fingerprint:
                viewport_script = f"""
                Object.defineProperty(screen, 'width', {{
                    get: () => {fingerprint['browser']['screen_width']},
                }});
                Object.defineProperty(screen, 'height', {{
                    get: () => {fingerprint['browser']['screen_height']},
                }});
                """
                
                self.driver.execute_script(viewport_script)
                self.logger.debug(f"Applied random cookies and state for {self.profile_name}")
            
        except Exception as e:
            self.logger.warning(f"Error applying random cookies and state: {e}")
    

    def close_browser(self):
        """Закриває браузер та очищує ресурси"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
            
            # Очищуємо тимчасову папку профілю
            if self.temp_profile_dir and os.path.exists(self.temp_profile_dir):
                import shutil
                shutil.rmtree(self.temp_profile_dir, ignore_errors=True)
                self.temp_profile_dir = None
            
            # Очищуємо тимчасові папки extension
            for ext_dir in self.extension_dirs:
                if os.path.exists(ext_dir):
                    try:
                        shutil.rmtree(ext_dir, ignore_errors=True)
                    except:
                        pass
            self.extension_dirs.clear()
            
            self.logger.info(f"Closed browser for {self.profile_name}")
            
        except Exception as e:
            self.logger.error(f"Error closing browser for {self.profile_name}: {e}")
    
    def get_browser_status(self) -> Dict[str, Any]:
        """Повертає статус браузера"""
        return {
            "profile_name": self.profile_name,
            "is_open": self.driver is not None,
            "temp_profile_dir": self.temp_profile_dir,
            "fingerprint_applied": bool(self.fingerprint_manager.get_current_fingerprint())
        }
    
    def navigate_to_url(self, url: str, wait_for_load: bool = True) -> bool:
        """Переходить на URL з додатковими перевірками"""
        try:
            if not self.driver:
                self.logger.error("Browser not initialized")
                return False
            
            self.driver.get(url)
            
            if wait_for_load:
                # Чекаємо завантаження сторінки
                time.sleep(2)
                
                # Перевіряємо чи сторінка завантажилась
                ready_state = self.driver.execute_script("return document.readyState")
                if ready_state != "complete":
                    time.sleep(3)  # Додаткова затримка
            
            self.logger.info(f"Navigated to {url} for {self.profile_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error navigating to {url} for {self.profile_name}: {e}")
            return False
    
    def take_screenshot(self, filename: str = None) -> str:
        """Робить скріншот"""
        try:
            if not self.driver:
                raise ValueError("Browser not initialized")
            
            if not filename:
                timestamp = int(time.time())
                filename = f"screenshot_{self.profile_name}_{timestamp}.png"
            
            screenshot_path = os.path.join(self.profile_path, filename)
            self.driver.save_screenshot(screenshot_path)
            
            self.logger.info(f"Screenshot saved: {screenshot_path}")
            return screenshot_path
            
        except Exception as e:
            self.logger.error(f"Error taking screenshot for {self.profile_name}: {e}")
            return None