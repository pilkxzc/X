#!/usr/bin/env python3
"""
🧪 Тестування UI додатку
"""

import os
import sys
import json
from pathlib import Path

def test_dependencies():
    """Тестує наявність всіх залежностей"""
    print("🔍 Перевірка залежностей...")
    
    required_packages = [
        'customtkinter',
        'pillow',
        'aiogram',
        'undetected_chromedriver',
        'selenium'
    ]
    
    missing = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Відсутні залежності: {', '.join(missing)}")
        print(f"Виконайте: pip install {' '.join(missing)}")
        return False
    
    print("✅ Всі залежності встановлені")
    return True

def test_file_structure():
    """Тестує структуру файлів"""
    print("\n📁 Перевірка структури файлів...")
    
    required_files = [
        'ui_app.py',
        'launcher.py',
        'ui_backend_integration.py',
        'core/worker.py',
        'core/anti_detection.py',
        'core/undetected_browser.py',
        'telegram_bot/bot.py',
        'requirements.txt'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n❌ Відсутні файли: {', '.join(missing_files)}")
        return False
    
    print("✅ Всі файли на місці")
    return True

def test_config():
    """Тестує конфігурацію"""
    print("\n⚙️ Перевірка конфігурації...")
    
    if not os.path.exists('config.json'):
        print("❌ config.json не знайдено")
        print("💡 Запустіть: python quick_setup.py")
        return False
    
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        required_keys = ['telegram_token', 'owner_id']
        missing_keys = [key for key in required_keys if key not in config]
        
        if missing_keys:
            print(f"❌ Відсутні ключі в config.json: {', '.join(missing_keys)}")
            return False
        
        print("✅ config.json валідний")
        return True
        
    except Exception as e:
        print(f"❌ Помилка читання config.json: {e}")
        return False

def test_directories():
    """Тестує необхідні директорії"""
    print("\n📂 Перевірка директорій...")
    
    required_dirs = ['profiles', 'tasks', 'core', 'telegram_bot']
    
    for dir_name in required_dirs:
        if os.path.exists(dir_name) and os.path.isdir(dir_name):
            print(f"✅ {dir_name}/")
        else:
            print(f"❌ {dir_name}/")
            try:
                os.makedirs(dir_name, exist_ok=True)
                print(f"  🔧 Створено {dir_name}/")
            except Exception as e:
                print(f"  ❌ Не вдалося створити {dir_name}/: {e}")
                return False
    
    # Перевіряємо tasks.json
    tasks_file = 'tasks/tasks.json'
    if not os.path.exists(tasks_file):
        try:
            with open(tasks_file, 'w', encoding='utf-8') as f:
                json.dump({"tasks": []}, f, indent=2)
            print("🔧 Створено tasks/tasks.json")
        except Exception as e:
            print(f"❌ Не вдалося створити tasks.json: {e}")
            return False
    
    print("✅ Всі директорії готові")
    return True

def test_ui_import():
    """Тестує імпорт UI модулів"""
    print("\n🖥️ Тестування імпорту UI...")
    
    try:
        # Додаємо поточну папку до path
        sys.path.insert(0, '.')
        
        # Тестуємо імпорт основних модулів
        print("  Імпорт ui_backend_integration...")
        import ui_backend_integration
        print("  ✅ ui_backend_integration")
        
        print("  Імпорт customtkinter...")
        import customtkinter
        print("  ✅ customtkinter")
        
        print("  Перевірка backend bridge...")
        bridge = ui_backend_integration.get_backend_bridge()
        print("  ✅ backend bridge")
        
        print("✅ Імпорт UI модулів успішний")
        return True
        
    except Exception as e:
        print(f"❌ Помилка імпорту: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_tests():
    """Запускає всі тести"""
    print("🧪 ТЕСТУВАННЯ UI ДОДАТКУ")
    print("=" * 40)
    
    tests = [
        ("Залежності", test_dependencies),
        ("Структура файлів", test_file_structure),
        ("Директорії", test_directories),
        ("Конфігурація", test_config),
        ("Імпорт UI", test_ui_import)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Критична помилка в тесті '{test_name}': {e}")
            results.append((test_name, False))
    
    # Підсумки
    print("\n" + "=" * 40)
    print("📊 РЕЗУЛЬТАТИ ТЕСТУВАННЯ")
    print("=" * 40)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ ПРОЙДЕНО" if result else "❌ ПРОВАЛЕНО"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Результат: {passed}/{total} тестів пройдено")
    
    if passed == total:
        print("🎉 Всі тести пройдені! UI готовий до запуску.")
        print("\n🚀 Для запуску виконайте:")
        print("   python launcher.py")
        print("   або")
        print("   python ui_app.py")
        return True
    else:
        print("❌ Деякі тести провалені. Виправте проблеми перед запуском UI.")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)