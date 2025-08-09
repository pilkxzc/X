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
        
        # Ініціалізуємо fingerprint та cookie managers
        self.fingerprint_manager = DeviceFingerprintManager(profile_path)
        self.cookie_randomizer = CookieRandomizer(profile_path)
        
        # Завантажуємо конфігурацію профілю
        self.config = self._load_profile_config()
        
    def _load_profile_config(self) -> Dict[str, Any]:
        """Завантажує конфігурацію профілю"""
        config_path = os.path.join(self.profile_path, "config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading config: {e}")
        return {}
    
    def _create_unique_temp_profile(self) -> str:
        """Створює унікальну тимчасову папку профілю для кожного запуску"""
        try:
            # Створюємо унікальну тимчасову папку
            timestamp = int(time.time())
            random_suffix = random.randint(1000, 9999)
            temp_name = f"undetected_profile_{self.profile_name}_{timestamp}_{random_suffix}"
            
            # Використовуємо системну temp папку
            system_temp = tempfile.gettempdir()
            temp_profile_path = os.path.join(system_temp, temp_name)
            
            # Створюємо папку
            os.makedirs(temp_profile_path, exist_ok=True)
            
            # Копіюємо існуючі дані браузера якщо є
            if os.path.exists(self.browser_data_dir):
                self.logger.info(f"Copying existing browser data from {self.browser_data_dir}")
                for item in os.listdir(self.browser_data_dir):
                    src = os.path.join(self.browser_data_dir, item)
                    dst = os.path.join(temp_profile_path, item)
                    try:
                        if os.path.isdir(src):
                            shutil.copytree(src, dst, dirs_exist_ok=True)
                        else:
                            shutil.copy2(src, dst)
                    except Exception as e:
                        self.logger.warning(f"Could not copy {item}: {e}")
            
            self.logger.info(f"Created unique temp profile: {temp_profile_path}")
            return temp_profile_path
            
        except Exception as e:
            self.logger.error(f"Error creating temp profile: {e}")
            # Fallback до основної папки
            return self.browser_data_dir
    
    def _get_undetected_chrome_options(self) -> Options:
        """Створює унікальні Chrome опції для максимальної невидимості"""
        options = Options()
        
        # Отримуємо fingerprint для унікальних налаштувань
        fingerprint = self.fingerprint_manager.get_fingerprint()
        
        # Базові undetected опції
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Унікальні налаштування з fingerprint
        options.add_argument(f"--window-size={fingerprint['browser']['inner_width']},{fingerprint['browser']['inner_height']}")
        
        # Рандомні user agent (буде перезаписаний)
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]
        options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        # Мовні налаштування з fingerprint
        options.add_argument(f"--lang={fingerprint['language']['language']}")
        options.add_experimental_option('prefs', {
            'intl.accept_languages': fingerprint['language']['accept_language'],
            'profile.default_content_setting_values.notifications': 2,
            'profile.default_content_settings.popups': 0,
            'profile.managed_default_content_settings.images': 1,
        })
        
        # Додаткові stealth опції
        options.add_argument("--disable-extensions-file-access-check")
        options.add_argument("--disable-extensions-http-throttling")
        options.add_argument("--disable-extensions-except")
        options.add_argument("--disable-component-extensions-with-background-pages")
        options.add_argument("--disable-default-apps")
        options.add_argument("--disable-sync")
        options.add_argument("--disable-translate")
        options.add_argument("--hide-scrollbars")
        options.add_argument("--disable-features=TranslateUI")
        options.add_argument("--disable-features=BlinkGenPropertyTrees")
        options.add_argument("--disable-ipc-flooding-protection")
        
        # Memory та performance оптимізації
        options.add_argument("--memory-pressure-off")
        options.add_argument("--max_old_space_size=4096")
        options.add_argument("--disable-background-timer-throttling")
        options.add_argument("--disable-renderer-backgrounding")
        options.add_argument("--disable-backgrounding-occluded-windows")
        
        # Рандомні viewport налаштування
        viewport_width = fingerprint['browser']['screen_width'] + random.randint(-50, 50)
        viewport_height = fingerprint['browser']['screen_height'] + random.randint(-50, 50)
        options.add_argument(f"--window-size={viewport_width},{viewport_height}")
        
        return options
    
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
            
            # Створюємо унікальний браузер з випадковою версією
            version_main = random.choice([119, 120, 121, 122])  # Останні версії Chrome
            
            self.driver = uc.Chrome(
                options=options,
                version_main=version_main,
                driver_executable_path=None,  # Дозволяємо undetected-chromedriver знайти драйвер
                browser_executable_path=None,  # Використовуємо системний Chrome
                user_data_dir=self.temp_profile_dir,
                use_subprocess=True,
                debug=False
            )
            
            # Застосовуємо додаткові fingerprint modifications
            self._apply_advanced_stealth()
            
            # Застосовуємо рандомні кукі та стан
            self._apply_random_cookies_and_state()
            
            self.logger.info(f"Created undetected browser for {self.profile_name}")
            return self.driver
            
        except Exception as e:
            self.logger.error(f"Error creating undetected browser: {e}")
            raise
    
    def _apply_advanced_stealth(self):
        """Застосовує розширені stealth modifications"""
        try:
            fingerprint = self.fingerprint_manager.get_fingerprint()
            
            # JavaScript injection для повної маскування
            stealth_script = f"""
            // Hardware spoofing
            Object.defineProperty(navigator, 'hardwareConcurrency', {{
                get: () => {fingerprint['hardware']['hardware_concurrency']}
            }});
            
            Object.defineProperty(navigator, 'deviceMemory', {{
                get: () => {fingerprint['hardware']['device_memory']}
            }});
            
            Object.defineProperty(navigator, 'platform', {{
                get: () => '{fingerprint['hardware']['platform']}'
            }});
            
            // Screen spoofing
            Object.defineProperty(screen, 'width', {{
                get: () => {fingerprint['browser']['screen_width']}
            }});
            Object.defineProperty(screen, 'height', {{
                get: () => {fingerprint['browser']['screen_height']}
            }});
            
            // Language spoofing
            Object.defineProperty(navigator, 'language', {{
                get: () => '{fingerprint['language']['language']}'
            }});
            Object.defineProperty(navigator, 'languages', {{
                get: () => {json.dumps(fingerprint['language']['languages'])}
            }});
            
            // Remove webdriver property
            Object.defineProperty(navigator, 'webdriver', {{
                get: () => undefined
            }});
            
            // Remove automation indicators
            window.chrome = {{
                runtime: {{}}
            }};
            
            // Override permissions
            Object.defineProperty(navigator, 'permissions', {{
                get: () => ({{
                    query: async (permission) => ({{
                        state: '{random.choice(["granted", "denied", "prompt"])}'
                    }})
                }})
            }});
            
            // Canvas fingerprint randomization
            const getContext = HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext = function(type, ...args) {{
                const context = getContext.call(this, type, ...args);
                if (type === '2d') {{
                    const getImageData = context.getImageData;
                    context.getImageData = function(...args) {{
                        const imageData = getImageData.apply(this, args);
                        // Add noise to make unique fingerprint
                        for (let i = 0; i < imageData.data.length; i += 4) {{
                            imageData.data[i] += Math.floor(Math.random() * 3) - 1;
                            imageData.data[i + 1] += Math.floor(Math.random() * 3) - 1;
                            imageData.data[i + 2] += Math.floor(Math.random() * 3) - 1;
                        }}
                        return imageData;
                    }};
                }}
                return context;
            }};
            
            // Console log to verify
            console.log('🔒 Advanced stealth applied - Device ID: {fingerprint["device_id"][:8]}...');
            """
            
            # Виконуємо script
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': stealth_script
            })
            
        except Exception as e:
            self.logger.error(f"Error applying advanced stealth: {e}")
    
    def _apply_random_cookies_and_state(self):
        """Застосовує рандомні кукі та browser state"""
        try:
            # Генеруємо рандомні кукі
            cookies = self.cookie_randomizer.generate_random_cookies("twitter.com")
            
            # Переходимо на Twitter щоб встановити кукі
            self.driver.get("https://twitter.com")
            time.sleep(2)
            
            # Встановлюємо кукі
            for cookie in cookies:
                try:
                    # Selenium формат кукі
                    selenium_cookie = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie.get('domain', 'twitter.com').replace('.', ''),
                        'path': cookie.get('path', '/'),
                    }
                    
                    # Додаємо додаткові поля якщо є
                    if 'expires' in cookie:
                        selenium_cookie['expiry'] = cookie['expires']
                    if 'httpOnly' in cookie:
                        selenium_cookie['httpOnly'] = cookie['httpOnly']
                    if 'secure' in cookie:
                        selenium_cookie['secure'] = cookie['secure']
                    
                    self.driver.add_cookie(selenium_cookie)
                    
                except Exception as e:
                    self.logger.warning(f"Could not set cookie {cookie['name']}: {e}")
            
            # Встановлюємо localStorage
            storage_script = self.cookie_randomizer.apply_random_local_storage(None, "twitter.com")
            if storage_script:
                # Витягуємо JS код з playwright evaluate
                storage_js = storage_script.args[0] if hasattr(storage_script, 'args') else str(storage_script)
                self.driver.execute_script(storage_js)
            
            self.logger.info(f"Applied {len(cookies)} random cookies and browser state")
            
        except Exception as e:
            self.logger.error(f"Error applying cookies and state: {e}")
    
    def get_current_url(self) -> str:
        """Повертає поточний URL"""
        if self.driver:
            return self.driver.current_url
        return ""
    
    def navigate_to(self, url: str):
        """Переходить до URL"""
        if self.driver:
            self.driver.get(url)
    
    def wait_for_element(self, selector: str, timeout: int = 10):
        """Чекає на елемент"""
        if self.driver:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        return None
    
    def close(self):
        """Закриває браузер та очищає тимчасові файли"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
            
            # Зберігаємо важливі дані назад у browser_data_dir
            if self.temp_profile_dir and os.path.exists(self.temp_profile_dir):
                self._save_session_data()
                
                # Очищаємо тимчасову папку
                try:
                    shutil.rmtree(self.temp_profile_dir, ignore_errors=True)
                    self.logger.info("Cleaned up temporary profile directory")
                except Exception as e:
                    self.logger.warning(f"Could not clean temp directory: {e}")
                
                self.temp_profile_dir = None
            
        except Exception as e:
            self.logger.error(f"Error closing browser: {e}")
    
    def _save_session_data(self):
        """Зберігає важливі дані сесії назад у постійну папку"""
        try:
            # Створюємо browser_data_dir якщо не існує
            os.makedirs(self.browser_data_dir, exist_ok=True)
            
            # Копіюємо важливі файли (cookies, preferences, etc.)
            important_items = [
                "Default/Cookies",
                "Default/Preferences", 
                "Default/Local State",
                "Default/Web Data",
                "Default/History"
            ]
            
            for item in important_items:
                src = os.path.join(self.temp_profile_dir, item)
                if os.path.exists(src):
                    dst = os.path.join(self.browser_data_dir, item)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    try:
                        if os.path.isdir(src):
                            if os.path.exists(dst):
                                shutil.rmtree(dst)
                            shutil.copytree(src, dst)
                        else:
                            shutil.copy2(src, dst)
                    except Exception as e:
                        self.logger.warning(f"Could not save {item}: {e}")
            
            self.logger.info("Session data saved successfully")
            
        except Exception as e:
            self.logger.error(f"Error saving session data: {e}")

    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()