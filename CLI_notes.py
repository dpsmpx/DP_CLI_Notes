import json
import os
import re
from datetime import datetime

# Путь для сохранения базы заметок
DATA_PATH = "/storage/emulated/0/Download/notes.json"

# Количество строк для отображения в режиме выбора
DISPLAY_LINES = 10

# Инициализация базы заметок
def load_notes():
    if os.path.exists(DATA_PATH):
        try:
            with open(DATA_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Ошибка загрузки базы: {e}")
            return []
    return []

def save_notes(notes):
    try:
        with open(DATA_PATH, 'w', encoding='utf-8') as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
        print(f"Заметки сохранены в {DATA_PATH}")
    except Exception as e:
        print(f"Ошибка сохранения: {e}")

# Функция для добавления гиперссылок в текст
def add_hyperlinks(text, notes):
    def replace_link(match):
        note_id = int(match.group(1))
        pos = int(match.group(2)) if match.group(2) else 0
        if 0 <= note_id < len(notes):
            return f"[Перейти к заметке {note_id}]"
        return match.group(0)
    return re.sub(r'\[link:(\d+):?(\d*)\]', replace_link, text)

# Очистка консоли
def clear_console():
    os.system('clear')  # Работает в Pydroid 3

# Основной класс заметок
class NotesApp:
    def __init__(self):
        self.notes = load_notes()

    def add_note(self):
        clear_console()
        print("Введите текст заметки (пробел в новой строке для завершения):")
        lines = []
        while True:
            line = input("> ")
            if line.strip() == ' ':
                break
            lines.append(line)
        text = '\n'.join(lines)
        clear_console()
        tags = input("Теги (через запятую): ")
        tags = [tag.strip() for tag in tags.split(',') if tag.strip()]
        note = {
            'id': len(self.notes),
            'text': text,
            'tags': tags,
            'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.notes.append(note)
        save_notes(self.notes)
        print("Заметка добавлена!")
        input("Нажмите Enter для продолжения...")

    def edit_note(self):
        clear_console()
        note_id = input("Введите ID заметки: ")
        try:
            note_id = int(note_id)
            if 0 <= note_id < len(self.notes):
                # Режим выбора строки
                text = self.notes[note_id]['text']
                lines = text.split('\n') if text else [""]
                current_line = 0
                while True:
                    clear_console()
                    # Отображение текста (только DISPLAY_LINES строк)
                    start = max(0, current_line - DISPLAY_LINES // 2)
                    end = min(len(lines), start + DISPLAY_LINES)
                    for i in range(start, end):
                        prefix = "> " if i == current_line else "  "
                        print(f"{prefix}{lines[i]}")
                    print("-" * 40)
                    print("Навигация: , (вверх), . (вниз), Enter (редактировать), пробел (выход)")
                    action = input("Действие: ")
                    if action == ',' and current_line > 0:
                        current_line -= 1
                    elif action == '.' and current_line < len(lines) - 1:
                        current_line += 1
                    elif action == ' ':
                        return
                    elif action == '':
                        # Редактирование выбранной строки
                        clear_console()
                        print(f"Редактирование строки {current_line}:")
                        print(f"  {lines[current_line]}")
                        print("Введите новый текст (введите '.' для сохранения , для выхода):")
                        new_lines = []
                        while True:
                            line = input("> ")
                            if line.strip() == '.':
                                break
                            new_lines.append(line)
                            clear_console()
                            print(f"Редактирование строки {current_line}:")
                            for i, nl in enumerate(new_lines[:-1]):
                                print(f"  {nl}")
                            print(f"> {new_lines[-1] if new_lines else ''}")
                        # Замена строки
                        if new_lines:
                            new_text = '\n'.join(lines[:current_line] + new_lines + lines[current_line + 1:])
                            self.notes[note_id]['text'] = new_text
                        break
                # Обновление тегов
                clear_console()
                tags = input("Новые теги (через запятую): ")
                self.notes[note_id]['tags'] = [tag.strip() for tag in tags.split(',') if tag.strip()]
                self.notes[note_id]['created'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                save_notes(self.notes)
                print("Заметка обновлена!")
                input("Нажмите Enter для продолжения...")
            else:
                print("Неверный ID")
                input("Нажмите Enter для продолжения...")
        except ValueError:
            print("ID должен быть числом")
            input("Нажмите Enter для продолжения...")

    def delete_note(self):
        clear_console()
        note_id = input("Введите ID заметки: ")
        try:
            note_id = int(note_id)
            if 0 <= note_id < len(self.notes):
                self.notes.pop(note_id)
                for i, note in enumerate(self.notes):
                    note['id'] = i
                save_notes(self.notes)
                print("Заметка удалена!")
            else:
                print("Неверный ID")
        except ValueError:
            print("ID должен быть числом")
        input("Нажмите Enter для продолжения...")

    def search_notes(self):
        clear_console()
        query = input("Поиск (ключевые слова или теги): ")
        results = []
        for note in self.notes:
            if query.lower() in note['text'].lower() or query.lower() in ' '.join(note['tags']).lower():
                results.append(note)
        self.display_notes(results)
        input("Нажмите Enter для продолжения...")

    def display_notes(self, notes):
        clear_console()
        if not notes:
            print("Заметки не найдены")
            return
        for note in notes:
            text_with_links = add_hyperlinks(note['text'], self.notes)
            print(f"ID: {note['id']} | Дата: {note['created']}")
            print(f"Текст: {text_with_links}")
            print(f"Теги: {', '.join(note['tags'])}")
            print("-" * 40)

    def follow_link(self):
        clear_console()
        link = input("Введите ID заметки для перехода: ")
        try:
            note_id = int(link)
            if 0 <= note_id < len(self.notes):
                self.display_notes([self.notes[note_id]])
            else:
                print("Неверный ID")
        except ValueError:
            print("ID должен быть числом")
        input("Нажмите Enter для продолжения...")

    def run(self):
        while True:
            clear_console()
            print("=== Заметки ===")
            print("1. Добавить заметку")
            print("2. Редактировать заметку")
            print("3. Удалить заметку")
            print("4. Поиск заметок")
            print("5. Показать все заметки")
            print("6. Перейти по ссылке")
            print("7. Выход")
            choice = input("Выбор: ")
            if choice == '1':
                self.add_note()
            elif choice == '2':
                self.edit_note()
            elif choice == '3':
                self.delete_note()
            elif choice == '4':
                self.search_notes()
            elif choice == '5':
                self.display_notes(self.notes)
                input("Нажмите Enter для продолжения...")
            elif choice == '6':
                self.follow_link()
            elif choice == '7':
                break
            else:
                clear_console()
                print("Неверный выбор")
                input("Нажмите Enter для продолжения...")

if __name__ == "__main__":
    app = NotesApp()
    app.run()