"""
Модуль для розширеної анти-детекції браузера та обходу систем захисту
"""
import random
import asyncio
import time
from typing import Dict, List, Optional
import logging


class AntiDetectionManager:
    """Управляє всіма аспектами анти-детекції"""
    
    def __init__(self):
        self.logger = logging.getLogger('AntiDetection')
        
    def get_advanced_browser_args(self) -> List[str]:
        """Повертає розширений список аргументів браузера для кращої анти-детекції"""
        return [
            # Основні анти-детекція параметри
            "--disable-blink-features=AutomationControlled",
            "--disable-automation",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding",
            "--disable-features=TranslateUI",
            "--disable-ipc-flooding-protection",
            
            # Приховування webdriver
            "--exclude-switches=enable-automation",
            "--exclude-switches=enable-logging",
            
            # Стабільність
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            
            # Мімікрія під звичайний браузер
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
    
    def get_realistic_user_agents(self) -> List[str]:
        """Повертає список реалістичних User-Agent для різних пристроїв"""
        return [
            # Windows Chrome (найпопулярніші версії)
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            
            # Windows Firefox
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
            
            # Windows Edge
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
            
            # macOS Chrome
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            
            # macOS Safari
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
            
            # Linux Chrome
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        ]
    
    def get_viewport_sizes(self) -> List[Dict[str, int]]:
        """Повертає список реалістичних розмірів вікна"""
        return [
            {"width": 1920, "height": 1080},  # Full HD
            {"width": 1366, "height": 768},   # Популярний розмір ноутбука
            {"width": 1440, "height": 900},   # MacBook
            {"width": 1536, "height": 864},   # Scaled HD
            {"width": 1600, "height": 900},   # Widescreen
            {"width": 1280, "height": 720},   # HD
            {"width": 1024, "height": 768},   # Старіший стандарт
        ]
    
    async def setup_browser_stealth(self, page) -> None:
        """Налаштовує скритність браузера після ініціалізації"""
        try:
            # Видаляємо webdriver властивість
            await page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
            """)
            
            # Перевизначаємо plugins
            await page.add_init_script("""
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
            """)
            
            # Перевизначаємо languages
            await page.add_init_script("""
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
            """)
            
            # Приховуємо headless режим
            await page.add_init_script("""
                Object.defineProperty(navigator, 'headless', {
                    get: () => false,
                });
            """)
            
            # Емулюємо permissions
            await page.add_init_script("""
                const originalQuery = window.navigator.permissions.query;
                return window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );
            """)
            
            self.logger.info("Browser stealth setup completed")
            
        except Exception as e:
            self.logger.error(f"Error setting up browser stealth: {e}")
    
    def get_random_headers(self) -> Dict[str, str]:
        """Генерує рандомні, але реалістичні HTTP заголовки"""
        accept_languages = [
            "en-US,en;q=0.9",
            "en-US,en;q=0.9,uk;q=0.8",
            "en-US,en;q=0.9,ru;q=0.8",
            "en-GB,en;q=0.9,en-US;q=0.8",
        ]
        
        return {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': random.choice(accept_languages),
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
        }
    
    async def random_mouse_movement(self, page) -> None:
        """Імітує природні рухи миші"""
        try:
            viewport = await page.viewport_size()
            if not viewport:
                return
                
            # Генеруємо кілька рандомних рухів
            for _ in range(random.randint(2, 5)):
                x = random.randint(50, viewport['width'] - 50)
                y = random.randint(50, viewport['height'] - 50)
                
                await page.mouse.move(x, y)
                await asyncio.sleep(random.uniform(0.1, 0.3))
                
        except Exception as e:
            self.logger.error(f"Error in random mouse movement: {e}")
    
    async def random_scroll(self, page) -> None:
        """Імітує природне прокручування"""
        try:
            # Рандомне прокручування вгору/вниз
            for _ in range(random.randint(1, 3)):
                delta_y = random.randint(-300, 300)
                await page.mouse.wheel(0, delta_y)
                await asyncio.sleep(random.uniform(0.5, 1.5))
                
        except Exception as e:
            self.logger.error(f"Error in random scroll: {e}")
    
    async def simulate_human_behavior(self, page) -> None:
        """Симулює людську поведінку на сторінці"""
        try:
            # Рандомна пауза перед початком дій
            await asyncio.sleep(random.uniform(1, 3))
            
            # Рандомні рухи миші
            if random.choice([True, False]):
                await self.random_mouse_movement(page)
            
            # Рандомне прокручування
            if random.choice([True, False]):
                await self.random_scroll(page)
                
            # Додаткова пауза
            await asyncio.sleep(random.uniform(0.5, 2))
            
        except Exception as e:
            self.logger.error(f"Error simulating human behavior: {e}")


class RateLimiter:
    """Управляє швидкістю виконання дій для уникнення підозр"""
    
    def __init__(self):
        self.action_history: Dict[str, List[float]] = {}
        self.logger = logging.getLogger('RateLimiter')
    
    def should_wait(self, action_type: str, profile_id: str) -> float:
        """Визначає, чи потрібно почекати перед виконанням дії"""
        key = f"{profile_id}_{action_type}"
        current_time = time.time()
        
        if key not in self.action_history:
            self.action_history[key] = []
        
        # Очищуємо стару історію (старше 1 години)
        self.action_history[key] = [
            t for t in self.action_history[key] 
            if current_time - t < 3600
        ]
        
        # Правила rate limiting
        recent_actions = len([
            t for t in self.action_history[key]
            if current_time - t < 300  # За останні 5 хвилин
        ])
        
        # Адаптивні затримки залежно від типу дії
        delays = {
            'like': {'max_per_5min': 10, 'base_delay': (2, 8)},
            'follow': {'max_per_5min': 5, 'base_delay': (5, 15)},
            'comment': {'max_per_5min': 3, 'base_delay': (10, 30)},
            'retweet': {'max_per_5min': 8, 'base_delay': (3, 10)},
            'visit': {'max_per_5min': 20, 'base_delay': (1, 3)},
        }
        
        rule = delays.get(action_type, {'max_per_5min': 5, 'base_delay': (5, 15)})
        
        # Якщо перевищено ліміт - довга затримка
        if recent_actions >= rule['max_per_5min']:
            wait_time = random.uniform(300, 600)  # 5-10 хвилин
            self.logger.warning(f"Rate limit exceeded for {action_type}, waiting {wait_time:.1f}s")
            return wait_time
        
        # Звичайна затримка
        min_delay, max_delay = rule['base_delay']
        
        # Збільшуємо затримку якщо багато недавніх дій
        multiplier = 1 + (recent_actions * 0.3)
        wait_time = random.uniform(min_delay, max_delay) * multiplier
        
        return wait_time
    
    def record_action(self, action_type: str, profile_id: str):
        """Записує виконану дію"""
        key = f"{profile_id}_{action_type}"
        current_time = time.time()
        
        if key not in self.action_history:
            self.action_history[key] = []
        
        self.action_history[key].append(current_time)
        self.logger.info(f"Recorded {action_type} action for {profile_id}")


class SessionManager:
    """Покращене управління сесіями"""
    
    def __init__(self):
        self.logger = logging.getLogger('SessionManager')
    
    async def save_enhanced_session(self, page, profile_path: str) -> bool:
        """Зберігає розширену інформацію про сесію"""
        try:
            # Отримуємо cookies
            cookies = await page.context.cookies()
            
            # Отримуємо localStorage
            local_storage = await page.evaluate("""
                () => {
                    const storage = {};
                    for (let i = 0; i < localStorage.length; i++) {
                        const key = localStorage.key(i);
                        storage[key] = localStorage.getItem(key);
                    }
                    return storage;
                }
            """)
            
            # Отримуємо sessionStorage
            session_storage = await page.evaluate("""
                () => {
                    const storage = {};
                    for (let i = 0; i < sessionStorage.length; i++) {
                        const key = sessionStorage.key(i);
                        storage[key] = sessionStorage.getItem(key);
                    }
                    return storage;
                }
            """)
            
            session_data = {
                "cookies": cookies,
                "localStorage": local_storage,
                "sessionStorage": session_storage,
                "timestamp": time.time(),
                "url": page.url,
                "user_agent": await page.evaluate("navigator.userAgent")
            }
            
            import json
            import os
            
            session_file = os.path.join(profile_path, "session.json")
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Enhanced session saved to {session_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving enhanced session: {e}")
            return False
    
    async def restore_enhanced_session(self, page, profile_path: str) -> bool:
        """Відновлює розширену сесію"""
        try:
            import json
            import os
            
            session_file = os.path.join(profile_path, "session.json")
            if not os.path.exists(session_file):
                return False
            
            with open(session_file, "r", encoding="utf-8") as f:
                session_data = json.load(f)
            
            # Встановлюємо cookies
            if "cookies" in session_data:
                await page.context.add_cookies(session_data["cookies"])
            
            # Переходимо на збережену сторінку
            if "url" in session_data and "twitter.com" in session_data["url"]:
                await page.goto(session_data["url"])
            else:
                await page.goto("https://twitter.com")
            
            # Відновлюємо localStorage
            if "localStorage" in session_data:
                for key, value in session_data["localStorage"].items():
                    await page.evaluate(f"localStorage.setItem('{key}', '{value}')")
            
            # Відновлюємо sessionStorage
            if "sessionStorage" in session_data:
                for key, value in session_data["sessionStorage"].items():
                    await page.evaluate(f"sessionStorage.setItem('{key}', '{value}')")
            
            self.logger.info("Enhanced session restored successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error restoring enhanced session: {e}")
            return False