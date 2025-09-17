import pyautogui
import pytesseract
from PIL import ImageGrab
import time
import keyboard
from itertools import product

# Путь к Tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

key_to_press = 't'
interval = 0.01

# Наборы подходящих навыков для выживщих (будут находиться выжившие с хотя бы двумя навыками из каждого набора)
phrase_sets = [
    [
        "Никогда не болеет", "Излечился от кровавой чумы", "Излечилась от кровавой чумы", "Бессмертная", "Никогда не плачет", "Стойкий", "Стойкая",
        "Крепкий иммунитет", "Бессмертный", "В драке обороняется", "Трудно убить", "Выигрывал все споры на слабо", "Выигрывала все споры на слабо",
        "Несокрушимый", "Несокрушимая", "Держит удар", "Жизнеспособный", "Жизнеспособная", "Несгибаемая", "Несгибаемый гвоздь"
    ],
    ["Одежда с потайными карманами", "Не знает усталости", "Безумный обмен веществ"],
    ["Донор крови", "Очень ответственный", "Очень ответственная", "Трудоголик"]
]
# Области, в которых находится окно навыков (можно отследить через Paint на изображении скриншота)
regions = [
    (373, 360, 670, 440),
    (818, 360, 1110, 440),
    (1255, 360, 1550, 440),
]

# OCR-ошибки: возможные замены (НЕ ТРОГАТЬ)
ocr_mistakes = {
    "п": ["л"],
    "л": ["п"],
}

def expand_word_variants(word):
    letters = []
    for char in word:
        variants = [char] + ocr_mistakes.get(char, [])
        letters.append(variants)
    return ["".join(combo) for combo in product(*letters)]
    
# min_matches - количество совпадений с навыками из набора для подбора выжившего
def fuzzy_match_set(text, phrase_set, min_matches=2):
    text = text.lower()
    match_count = 0
    for phrase in phrase_set:
        variants = expand_word_variants(phrase.lower())
        if any(v in text for v in variants):
            match_count += 1
        if match_count >= min_matches:
            return True
    return False

def get_region_index_by_mouse():
    x, _ = pyautogui.position()
    for i, (x1, y1, x2, y2) in enumerate(regions):
        if x1 <= x <= x2:
            print(f"Мышь в области #{i + 1}")
            return i
    print("Мышь вне отслеживаемых областей")
    return None

def capture_and_check(region_index):
    x1, y1, x2, y2 = regions[region_index]
    bbox = (x1, y1, x2, y2)
    screenshot = ImageGrab.grab(bbox=bbox)
    screenshot = screenshot.convert('L')
    screenshot = screenshot.point(lambda x: 0 if x < 128 else 255, '1')

    custom_config = r'--oem 3 --psm 6 -l rus'
    text = pytesseract.image_to_string(screenshot, config=custom_config)
    print(f"[OCR] Найден текст:\n{text.strip()}")

    for i, phrase_set in enumerate(phrase_sets):
        if fuzzy_match_set(text, phrase_set):
            print(f"Найдено 2+ совпадения в наборе #{i + 1}")
            return True
    return False

def move_mouse_to_next_region(current_index):
    if current_index + 1 >= len(regions):
        return False
    x1, y1, x2, y2 = regions[current_index + 1]
    center_x = (x1 + x2) // 2
    center_y = ((y1 + y2) // 2) + 100
    pyautogui.moveTo(center_x, center_y, duration=0.2)
    print(f"Переход к региону #{current_index + 2}")
    return True

def run_monitoring():
    current_index = get_region_index_by_mouse()
    if current_index is None:
        return

    while current_index < len(regions):
        pyautogui.press(key_to_press)
        time.sleep(interval)

        if capture_and_check(current_index):
            print(f"Совпадение в области #{current_index + 1}")
            if not move_mouse_to_next_region(current_index):
                print("Поиск завершен.")
                break
            current_index += 1
            time.sleep(1)
        else:
            continue

def main_loop():
    print("Готов к запуску. Нажмите 'T'. Ctrl+C — выход.")
    while True:
        keyboard.wait('t')
        print("\nЗапуск...")
        run_monitoring()
        print("Завершено. Нажмите 'T' снова.")

if __name__ == "__main__":
    main_loop()
