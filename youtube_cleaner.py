import os
import re
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def parse_user_input(user_input):
    """
    Разбирает ввод пользователя. Понимает одиночные числа и диапазоны (н-р: '1-5, 10, 12-15')
    """
    indices = set()
    tokens = re.findall(r'\d+-\d+|\d+', user_input)
    
    for token in tokens:
        if '-' in token:
            start, end = map(int, token.split('-'))
            indices.update(range(start, end + 1))
        else:
            indices.add(int(token))
    return indices

def start_mega_cleaner():
    print("="*50)
    print(" 1. ВЫБЕРИТЕ СКОРОСТЬ:")
    print("="*50)
    print("1. СПОКОЙНЫЙ (пауза 3 сек, безопасно)")
    print("2. ТУРБО     (пауза 0.2 сек, пулемет)")
    mode_choice = input("Выбор: ").strip()
    
    if mode_choice == "2":
        scroll_delay, click_delay, turbo_mode = 0.4, 0.2, True
    else:
        scroll_delay, click_delay, turbo_mode = 1.5, 3.0, False

    print("\nНастройка профиля браузера...")
    # ИСПРАВЛЕНО: Теперь папка создается прямо там, где лежит сам скрипт .py
    current_dir = os.path.dirname(os.path.abspath(__file__))
    profile_dir = os.path.join(current_dir, "yts_profile")
    
    options = uc.ChromeOptions()
    options.add_argument(f"--user-data-dir={profile_dir}")
    
    # Твоя 149-я версия Chrome
    driver = uc.Chrome(version_main=149, options=options)
    
    try:
        driver.get("https://www.youtube.com/feed/channels")
        
        try:
            WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.TAG_NAME, "ytd-channel-renderer")))
            print("[+] Авторизация успешна!")
        except:
            print("\n[!] Войди в аккаунт в браузере и нажми ENTER здесь...")
            input()

        print("\n[*] Сканирую подписки (листаю до упора вниз)...")
        current_names = []
        last_count, no_change_turns = 0, 0
        
        while no_change_turns < 5:
            driver.execute_script("window.scrollBy(0, 3000);")
            time.sleep(scroll_delay)
            found_elements = driver.find_elements(By.TAG_NAME, "ytd-channel-renderer")
            for el in found_elements:
                try:
                    name = el.find_element(By.ID, "text").text.strip()
                    if name and name not in current_names:
                        current_names.append(name)
                except:
                    continue
            if len(current_names) > last_count:
                last_count = len(current_names)
                no_change_turns = 0
                print(f"[~] Найдено каналов: {last_count}...")
            else:
                no_change_turns += 1
        
        if not current_names:
            print("[-] На Ютубе не найдено каналов.")
            return

        print("\n" + "="*60)
        print(f" ТВОИ ПОДПИСКИ (Всего: {len(current_names)}):")
        print("="*60)
        for idx, name in enumerate(current_names, 1):
            print(f"{idx}. {name}")
        print("="*60)
        
        print("\n" + "="*50)
        print(" 2. ВЫБЕРИТЕ ЛОГИКУ РАБОТЫ:")
        print("="*50)
        print("1. Ввести номера каналов, которые нужно ОСТАВИТЬ (Белый список)")
        print("2. Ввести номера каналов, которые нужно УДАЛИТЬ (Чёрный список)")
        logic_choice = input("Выбор: ").strip()
        
        print("\n[?] Введи номера каналов.")
        print("💡 МОЖНО ИСПОЛЬЗОВАТЬ ДИАПАЗОНЫ! Пример: 1-5 8 10-15")
        user_input = input("Ввод номеров: ")
        
        chosen_indices = parse_user_input(user_input)
        
        whitelist = []
        if logic_choice == "2":
            for idx, name in enumerate(current_names, 1):
                if idx not in chosen_indices:
                    whitelist.append(name)
        else:
            for idx in chosen_indices:
                if 1 <= idx <= len(current_names):
                    whitelist.append(current_names[idx - 1])
        
        print("\n" + "-"*50)
        print(f"[+] БУДЕТ СОХРАНЕНО {len(whitelist)} КАНАЛОВ:")
        for item in whitelist:
            print(f" -> ОСТАЕТСЯ: {item}")
        print("-"*50)
        
        input("\n⚠️ ВНИМАНИЕ! Нажми ENTER для запуска автоматического удаления лишнего...")
        
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
        
        processed_names = set()
        print("\n=== НАЧАЛО ЗАЧИСТКИ ===")
        fast_wait = WebDriverWait(driver, 1.5)
        
        while True:
            channels = driver.find_elements(By.TAG_NAME, "ytd-channel-renderer")
            target_channel = None
            channel_name = ""
            
            for channel in channels:
                try:
                    name = channel.find_element(By.ID, "text").text.strip()
                    if not name or name in processed_names:
                        continue
                    if name in whitelist:
                        print(f"[Пропуск] Оставляем: {name}")
                        processed_names.add(name)
                        continue
                    
                    target_channel = channel
                    channel_name = name
                    break
                except:
                    continue
            
            if not target_channel:
                driver.execute_script("window.scrollBy(0, 1500);")
                time.sleep(scroll_delay)
                new_channels = driver.find_elements(By.TAG_NAME, "ytd-channel-renderer")
                visible_names = [c.find_element(By.ID, "text").text.strip() for c in new_channels if c.find_element(By.ID, "text").text.strip()]
                if all(name in processed_names for name in visible_names):
                    print("\n[+] Готово! Все лишнее успешно зачищено.")
                    break
                else:
                    continue
            
            try:
                subscribe_btn = target_channel.find_element(By.XPATH, ".//ytd-subscribe-button-renderer//button")
                if not turbo_mode:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", subscribe_btn)
                    time.sleep(0.3)
                
                driver.execute_script("arguments[0].click();", subscribe_btn)
                confirm_button = fast_wait.until(EC.presence_of_element_located((By.XPATH, "//yt-button-renderer[@id='confirm-button']//button")))
                driver.execute_script("arguments[0].click();", confirm_button)
                
                print(f"[Удален] -> {channel_name}")
                processed_names.add(channel_name)
                time.sleep(click_delay)
            except:
                processed_names.add(channel_name)
                
    except Exception as main_error:
        print(f"\n[Ошибка]: {main_error}")
    finally:
        print("\nЗакрываем браузер...")
        driver.quit()

if __name__ == '__main__':
    start_mega_cleaner()