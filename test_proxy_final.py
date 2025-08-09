#!/usr/bin/env python3
"""
Фінальний тест проксі з extension
"""

import os
import sys
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_proxy_extension():
    try:
        print("🧪 ТЕСТУВАННЯ РОБОТИ ПРОКСІ З EXTENSION...")
        
        # Створюємо тестовий профіль з проксі
        from core.undetected_browser import UndetectedBrowserManager
        
        # Використовуємо існуючий профіль
        profile_path = "profiles/prof_1"
        if not os.path.exists(profile_path):
            print("❌ Профіль prof_1 не знайдено")
            return False
        
        browser_manager = UndetectedBrowserManager(profile_path)
        
        print("🌐 Створюємо браузер з проксі extension...")
        driver = browser_manager.create_undetected_browser(headless=False)
        
        if not driver:
            print("❌ Не вдалося створити браузер")
            return False
        
        print("✅ Браузер створено!")
        
        # Чекаємо трохи щоб extension ініціалізувався
        print("⏳ Чекаємо ініціалізацію extension...")
        time.sleep(5)
        
        # Перевіряємо IP
        print("🔍 Перевіряємо IP адресу...")
        driver.get("https://httpbin.org/ip")
        time.sleep(3)
        
        # Отримуємо відповідь
        try:
            page_source = driver.page_source
            print("📄 Відповідь сервера:")
            print(page_source[:500] + "...")
        except Exception as e:
            print(f"❌ Помилка отримання сторінки: {e}")
        
        # Перевіряємо на іншому сайті
        print("\n🔍 Перевіряємо на whatismyipaddress.com...")
        driver.get("https://whatismyipaddress.com/")
        time.sleep(5)
        
        print("✅ Тест завершено! Перевірте IP адресу в браузері.")
        
        # Залишаємо браузер відкритим для перевірки
        input("\n🔍 Перевірте IP адресу в браузері та натисніть Enter для закриття...")
        
        driver.quit()
        print("✅ Браузер закрито")
        
        return True
        
    except Exception as e:
        print(f"❌ Помилка тестування: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_proxy_extension()
    if success:
        print("\n🎉 ТЕСТ ПРОКСІ ЗАВЕРШЕНО!")
    else:
        print("\n💥 ТЕСТ ПРОКСІ ПРОВАЛЕНО!")
    
    sys.exit(0 if success else 1)