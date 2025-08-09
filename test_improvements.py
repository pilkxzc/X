#!/usr/bin/env python3
"""
Скрипт для тестування нових покращень системи
"""
import asyncio
import json
import logging
import sys
import os

# Додаємо поточну папку до шляху
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.anti_detection import AntiDetectionManager
from core.captcha_handler import CaptchaHandler, create_captcha_config_from_global_config
from core.retry_manager import RetryManager, STANDARD_RETRY
from core.proxy_manager import ProxyManager

# Налаштування логування
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('TestImprovements')

async def test_anti_detection():
    """Тест анти-детекції"""
    logger.info("🔍 Testing Anti-Detection Manager...")
    
    manager = AntiDetectionManager()
    
    # Тест генерації browser args
    args = manager.get_advanced_browser_args()
    logger.info(f"✅ Generated {len(args)} browser arguments")
    
    # Тест user agents
    user_agents = manager.get_realistic_user_agents()
    logger.info(f"✅ Got {len(user_agents)} realistic user agents")
    
    # Тест viewport sizes
    viewports = manager.get_viewport_sizes()
    logger.info(f"✅ Got {len(viewports)} viewport sizes")
    
    # Тест headers
    headers = manager.get_random_headers()
    logger.info(f"✅ Generated {len(headers)} HTTP headers")
    
    logger.info("✅ Anti-Detection Manager test completed")

async def test_captcha_handler():
    """Тест обробника капчі"""
    logger.info("🤖 Testing Captcha Handler...")
    
    # Завантажуємо конфігурацію
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
    except FileNotFoundError:
        logger.warning("config.json not found, using empty config")
        config = {}
    
    captcha_config = create_captcha_config_from_global_config(config)
    handler = CaptchaHandler(captcha_config)
    
    logger.info("✅ Captcha Handler initialized")
    
    # Можемо додати тести детекції, але без браузера поки що складно
    logger.info("✅ Captcha Handler test completed")

async def test_retry_manager():
    """Тест менеджера повторних спроб"""
    logger.info("🔄 Testing Retry Manager...")
    
    manager = RetryManager(STANDARD_RETRY)
    
    # Тест успішної функції
    async def success_func():
        return "success"
    
    result = await manager.execute_with_retry(success_func, operation_id="test_success")
    assert result == "success"
    logger.info("✅ Successful function test passed")
    
    # Тест функції з помилками
    attempts = 0
    async def failing_func():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise Exception("Test error")
        return "finally_success"
    
    attempts = 0
    result = await manager.execute_with_retry(failing_func, operation_id="test_retry")
    assert result == "finally_success"
    logger.info("✅ Retry mechanism test passed")
    
    logger.info("✅ Retry Manager test completed")

def test_proxy_manager():
    """Тест менеджера проксі"""
    logger.info("🌐 Testing Proxy Manager...")
    
    # Створюємо тестову конфігурацію
    config = {
        'proxy_rotation_enabled': True,
        'proxy_rotation_on_failure': True,
        'proxy_max_failures': 3,
        'proxy_test_timeout': 10
    }
    
    manager = ProxyManager(config)
    logger.info("✅ Proxy Manager initialized")
    
    # Тест статистики
    stats = manager.get_proxy_stats()
    logger.info(f"✅ Proxy stats: {stats}")
    
    logger.info("✅ Proxy Manager test completed")

async def test_integration():
    """Тест інтеграції всіх компонентів"""
    logger.info("🎯 Testing Integration...")
    
    # Імітуємо роботу TwitterAPI без браузера
    try:
        # Ініціалізуємо всі менеджери
        anti_detection = AntiDetectionManager()
        retry_manager = RetryManager(STANDARD_RETRY)
        
        # Завантажуємо конфігурацію
        try:
            with open("config.json", "r") as f:
                config = json.load(f)
        except FileNotFoundError:
            config = {}
        
        captcha_config = create_captcha_config_from_global_config(config)
        captcha_handler = CaptchaHandler(captcha_config)
        
        proxy_manager = ProxyManager(config)
        
        logger.info("✅ All managers initialized successfully")
        
        # Тест отримання проксі для профілю
        proxy_url = await proxy_manager.get_proxy_for_profile("test_profile")
        if proxy_url:
            logger.info(f"✅ Got proxy for test profile: {proxy_url}")
        else:
            logger.info("ℹ️ No proxy available for test profile")
        
        logger.info("✅ Integration test completed")
        
    except Exception as e:
        logger.error(f"❌ Integration test failed: {e}")
        raise

async def main():
    """Головна функція тестування"""
    logger.info("🚀 Starting comprehensive test of improvements...")
    
    try:
        await test_anti_detection()
        await test_captcha_handler()
        await test_retry_manager()
        test_proxy_manager()
        await test_integration()
        
        logger.info("🎉 All tests completed successfully!")
        logger.info("\n" + "="*50)
        logger.info("✅ Система готова до використання!")
        logger.info("📖 Детальну інформацію див. у ANTI_CAPTCHA_GUIDE.md")
        logger.info("🔧 Налаштуйте config.json згідно з вашими потребами")
        logger.info("="*50)
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)