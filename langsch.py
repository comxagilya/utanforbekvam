import csv
import os
import ast
import uuid

FILENAME = 'students_db.csv'
LANGUAGES = ['English', 'Swedish', 'French']

def generate_id():
    return str(uuid.uuid4())

def load_students():
    students = {}
    if os.path.exists(FILENAME):
        with open(FILENAME, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                student_id = row['id']
                name = row['name']
                age = row['age']
                language_classes = row.get('language_classes', '')
                grades_str = row.get('grades', '')
                if language_classes:
                    languages = set(language_classes.split(';'))
                else:
                    class_single = row.get('language_class', '')
                    languages = {class_single} if class_single else set()
                if grades_str:
                    try:
                        grades = ast.literal_eval(grades_str)
                    except Exception:
                        grades = {}
                else:
                    grades = {}
                students[student_id] = {'name': name, 'age': age, 'language_classes': languages, 'grades': grades}
    return students

def save_students(students):
    with open(FILENAME, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['id', 'name', 'age', 'language_classes', 'grades']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for student_id, info in students.items():
            languages_str = ';'.join(sorted(info['language_classes']))
            grades_str = str(info.get('grades', {}))
            writer.writerow({'id': student_id, 'name': info['name'], 'age': info['age'], 'language_classes': languages_str, 'grades': grades_str})

def input_nonempty(prompt):
    while True:
        inp = input(prompt).strip()
        if inp:
            return inp
        print("Поле не может быть пустым, попробуйте снова.")

def input_age(prompt):
    while True:
        age = input(prompt).strip()
        if age.isdigit() and 0 < int(age) < 150:
            return age
        print("Введите корректный возраст (число от 1 до 149).")

def input_languages():
    print('Выберите класс(ы) (можно несколько, через запятую):')
    for idx, lang in enumerate(LANGUAGES, 1):
        print(f'{idx}. {lang}')
    while True:
        choices = input('Введите номер(а) языка(ов), например 1,3: ').strip()
        selected_indexes = [c.strip() for c in choices.split(',') if c.strip() in ['1', '2', '3']]
        if selected_indexes:
            selected_languages = {LANGUAGES[int(i) - 1] for i in selected_indexes}
            return selected_languages
        else:
            print('Неверный выбор, попробуйте снова.')

def input_grades(selected_languages):
    grades = {}
    for lang in selected_languages:
        while True:
            try:
                grade_input = input(f'Введите оценку по {lang} в процентах (0-100): ').strip()
                grade = float(grade_input)
                if 0 <= grade <= 100:
                    grades[lang] = grade
                    break
                else:
                    print('Оценка должна быть от 0 до 100.')
            except ValueError:
                print('Пожалуйста, введите число.')
    return grades

def add_student(students):
    name = input_nonempty('Введите имя ученика: ')
    age = input_age('Введите возраст ученика: ')
    selected_languages = input_languages()
    grades = input_grades(selected_languages)
    # Проверяем, есть ли ученик с таким именем (IP не поменялся - ID всегда уникален)
    existing_id = None
    for sid, info in students.items():
        if info['name'].lower() == name.lower():
            existing_id = sid
            break
    if existing_id:
        print(f"Найден ученик с именем {name}. Обновляем данные...")
        if students[existing_id]['age'] != age:
            print(f"Обновляем возраст с {students[existing_id]['age']} на {age}.")
            students[existing_id]['age'] = age
        students[existing_id]['language_classes'].update(selected_languages)
        students[existing_id]['grades'].update(grades)
        print("Данные обновлены.")
    else:
        new_id = generate_id()
        students[new_id] = {'name': name, 'age': age, 'language_classes': selected_languages, 'grades': grades}
        print(f"Ученик {name} добавлен с ID {new_id}.")

def list_students(students):
    if not students:
        print('Список учеников пуст.')
        return
    print('Ученики:')
    for i, (student_id, info) in enumerate(students.items(), 1):
        languages_str = ', '.join(sorted(info['language_classes']))
        grades_str = ', '.join(f"{lang}: {info['grades'].get(lang, 'N/A')}%" for lang in sorted(info['language_classes']))
        print(f"{i}. ID: {student_id}, Имя: {info['name']}, Возраст: {info['age']}, Классы: {languages_str}, Оценки: {grades_str}")

def edit_student(students):
    student_id = input_nonempty("Введите ID ученика для редактирования: ")
    if student_id not in students:
        print("Ученик с таким ID не найден.")
        return
    student = students[student_id]
    print(f"Редактирование ученика {student['name']} (ID: {student_id})")
    new_name = input(f"Новое имя (оставьте пустым для сохранения текущего: {student['name']}): ").strip()
    if new_name:
        student['name'] = new_name
    new_age = input(f"Новый возраст (оставьте пустым для сохранения текущего: {student['age']}): ").strip()
    if new_age:
        if new_age.isdigit() and 0 < int(new_age) < 150:
            student['age'] = new_age
        else:
            print("Некорректный возраст. Изменения не сохранены.")
    print(f"Текущие классы: {', '.join(sorted(student['language_classes']))}")
    if input("Хотите изменить языковые классы? (д/н): ").lower().startswith('д'):
        new_languages = input_languages()
        student['language_classes'] = new_languages
        new_grades = input_grades(new_languages)
        student['grades'] = new_grades
    else:
        print("Языковые классы и оценки оставлены без изменений.")
    print("Данные ученика обновлены.")

def delete_student(students):
    student_id = input_nonempty("Введите ID ученика для удаления: ")
    if student_id not in students:
        print("Ученик с таким ID не найден.")
        return
    confirm = input(f"Вы уверены, что хотите удалить ученика {students[student_id]['name']}? (д/н): ").lower()
    if confirm == 'д':
        del students[student_id]
        print("Ученик удалён.")
    else:
        print("Удаление отменено.")

def main():
    students = load_students()
    while True:
        print('\nМеню:')
        print('1. Добавить или обновить ученика')
        print('2. Показать список учеников')
        print('3. Редактировать ученика')
        print('4. Удалить ученика')
        print('5. Выйти')
        choice = input('Введите номер действия: ').strip()
        if choice == '1':
            add_student(students)
            save_students(students)
        elif choice == '2':
            list_students(students)
        elif choice == '3':
            edit_student(students)
            save_students(students)
        elif choice == '4':
            delete_student(students)
            save_students(students)
        elif choice == '5':
            save_students(students)
            print('Данные сохранены. Выход.')
            break
        else:
            print('Неверный выбор, попробуйте снова.')

if __name__ == '__main__':
    main()
