import re  # Библиотека для работы с регулярными выражениями
import requests  # Для загрузки веб-страниц
import os  # Для работы с файловой системой
import unittest  # Для написания unit-тестов
from typing import List, Tuple, Optional  # Для аннотации типов (улучшает читаемость)


class MultipleChecker:
    MULTIPLE3 = r'^(0|1(01*0)*1)*$'
    BINARY = r'\b[01]+\b'

    def __init__(self):
        # re.compile() создает объект Pattern, который можно использовать много раз
        self.multiple3_pattern = re.compile(self.MULTIPLE3)
        self.binary_pattern = re.compile(self.BINARY)
        self.check_history = []

    def is_multiple(self, binary_string: str) -> bool:
        # ^[01]+$ означает: с начала строки (^) один или более символов [01] до конца строки ($)
        if not re.match(r'^[01]+$', binary_string):
            # Если проверка не прошла, выбрасываем исключение с пояснением
            raise ValueError(f"Строка '{binary_string}' должна содержать только символы '0' и '1'")

        result = bool(self.multiple3_pattern.fullmatch(binary_string))
        self.check_history.append({
            'binary': binary_string,
            'decimal': int(binary_string, 2),  # Преобразуем в десятичное число
            'is_multiple': result
        })
        return result

    def find_binary(self, text: str) -> List[str]:
        return self.binary_pattern.findall(text)

    def find_multiples(self, text: str) -> List[Tuple[
        str, int]]:  # Находит все кратные 3 числа, возвращает их в кортеж, состоящий из числа и его десятичного значения
        binary_number = self.find_binary(text)
        multiples = []
        for binary_num in binary_number:
            if self.is_multiple(binary_num):
                decimal = int(binary_num, 2)
                multiples.append((binary_num, decimal))
        return multiples

    def check_web(self, url: str) -> List[Tuple[str, int]]:  # Ищет в веб странице кратные 3 числа
        try:
            print(f"Загрузка страницы \"{url}\"")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            page_content = response.text  # HTML код страницы в виде строки
            print(f"Загружено {len(page_content)} символов")
            multiples = self.find_multiples(page_content)
            print(f"Найдено {len(multiples)} чисел кратных 3")
            return multiples

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при загрузке страницы: {e}")
            return []
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            return []

    def check_file(self, file_path: str) -> List[Tuple[str, int]]:  # Ищет в файле кратные 3 числа
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Файл \"{file_path}\" не найден")
            print(f"Чтение файла \"{file_path}\"")
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            multiples = self.find_multiples(content)
            print(f"Считано {len(content)} символов")
            print(f"Найдено {len(multiples)} чисел кратных 3")
            return multiples

        except FileNotFoundError as e:
            print(f"{e}")
            return []
        except PermissionError:
            print(f"Нет прав на чтение файла \"{file_path}\"")
            return []
        except UnicodeDecodeError:
            print(f"Не удается прочитать файл \"{file_path}\" - проблема с кодировкой")
            return []
        except Exception as e:
            print(f"Ошибка при чтении файла: {e}")
            return []

    def interactive_mode(self):
        print("\nИнтерактивный режим проверки")
        print("-" * 50)
        while True:
            print("\nВыберите действие:")
            print("1. Проверить одно двоичное число")
            print("2. Проверить текст с несколькими числами")
            print("3. Показать историю проверок")
            print("4. Вернуться в главное меню")
            choice = input("Введите число (1-4): ").strip()
            if choice == '1':
                self._check_single()
            elif choice == '2':
                self._check_text()
            elif choice == '3':
                self._show_history()
            elif choice == '4':
                print("Выход из интерактивного режима...")
                break
            else:
                print("Введите число от 1 до 4")

    def _check_single(self):
        print("Проверка одного числа:")
        while True:
            binary_input = input("\nВведите двоичное число или команду 'Назад': ").strip()я
            if binary_input.lower() == 'назад':
                break
            if not binary_input:
                print("Введите двоичное число или команду 'Назад': ")
                continue
            try:
                if self.is_multiple(binary_input):
                    decimal = int(binary_input, 2)
                    print(f"\nЧисло кратно 3")
                    print(f"   Двоичное: {binary_input}")
                    print(f"   Десятичное: {decimal}")
                    print(f"   Проверка: {decimal} ÷ 3 = {decimal / 3}")
                else:
                    decimal_value = int(binary_input, 2)
                    print(f"\nЧисло не кратно 3")
                    print(f"   Двоичное: {binary_input}")
                    print(f"   Десятичное: {decimal_value}")
            except ValueError as e:
                print(f"Ошибка: {e}")
                print("Двоичные числа должны состоять только из 0 и 1")
                print("Примеры: 101, 110, 1111")

    def _check_text(self):
        print("Проверка текста с несколькими числами:")
        print("Введите текст, содержащий двоичные числа:")
        print("(Пример: 'Вот числа 101, 110 и 111 для проверки')")
        text = input("\nТекст: ").strip()
        if not text:
            print("Введите текст!")
            return

        all_binary = self.find_binary(text)
        if not all_binary:
            print("\nВ тексте не найдено двоичных чисел")
            print("Двоичные числа должны состоять только из 0 и 1")
            return

        multiples = self.find_multiples(text)
        print(f"\nРезультаты анализа:")
        print(f"   Всего двоичных чисел в тексте: {len(all_binary)}")
        print(f"   Из них кратных 3: {len(multiples)}")

        if multiples:
            print("\nЧисла, кратные 3:")
            for i, (binary_num, decimal) in enumerate(multiples, 1):
                print(f"   {i}. {binary_num} ({decimal} в десятичной СС)")
        print("\nНайденные числа:")
        for i, binary_num in enumerate(all_binary, 1):
            decimal = int(binary_num, 2)
            if self.is_multiple(binary_num):
                status = "✔️"
                explanation = f"{decimal} ÷ 3 = {decimal // 3}"
            else:
                remainder = decimal % 3
                status = "❌"
                explanation = f"остаток {remainder}"
            print(f"   {i}. {binary_num} ({decimal}) - {status} ({explanation})")

    def _show_history(self):
        if not self.check_history:
            print("\nИстория проверок пуста")
            return
        print(f"\nИстория проверок (всего: {len(self.check_history)})")
        for i, record in enumerate(self.check_history, 1):
            status = "✔️" if record['is_multiple'] else "❌"
            print(f"{i}. {record['binary']} ({record['decimal']}) - {status}")

    def explain_regex(self):  # Объясняет работу регулярного выражения
        explanation = """
        ОБЪЯСНЕНИЕ РЕГУЛЯРНОГО ВЫРАЖЕНИЯ:
        Регулярное выражение: ^(0|1(01*0)*1)*$
        Разбираем по частям:
        1. ^ - начало строки
            Проверка начинается с начала строки
        2. (0|1(01*0)*1)* - основная группа, повторяемая 0 или более раз (*)
        3. Внутри группы:
            0 - просто ноль (0 кратен 3)
            | - ИЛИ
            1(01*0)*1 - сложный шаблон
        4. Разберем сложный шаблон 1(01*0)*1:
            1 - начинается с единицы
            (01*0)* - внутренняя группа, повторяемая 0 или более раз:
                0 - ноль
                1* - одна или несколько единиц
                0 - ноль
                1 - заканчивается единицей
        5. $ - конец строки

        МАТЕМАТИЧЕСКОЕ ОБОСНОВАНИЕ:
        Число в двоичной системе делится на 3, если разность между
        суммой цифр на четных позициях и суммой цифр на нечетных
        позициях делится на 3.
        Примеры:
        • 110 (6 в десятичной):
          Четные позиции: 1,0 - сумма 1
          Нечетные позиции: 1 - сумма 1
          Разность: 1 - 1 = 0 - делится на 3 

        • 101 (5 в десятичной):
          Четные позиции: 1,1 - сумма 2
          Нечетные позиции: 0 - сумма 0
          Разность: 2 - 0 = 2 - не делится на 3
        """
        print(explanation)

    def demo_examples(self):  # Демонстрация работы с примерами
        examples = [
            ("0", True, "0 кратен 3"),
            ("11", True, "3 (11₂) кратно 3"),
            ("110", True, "6 (110₂) кратно 3"),
            ("101", False, "5 (101₂) не кратно 3"),
            ("1001", True, "9 (1001₂) кратно 3"),
            ("1010", False, "10 (1010₂) не кратно 3"),
            ("1111", True, "15 (1111₂) кратно 3"),
        ]

        print("\nДемонстрационные примеры: ")
        for binary_str, expected, description in examples:
            try:
                result = self.is_multiple(binary_str)
                decimal = int(binary_str, 2)
                status = "✔️" if result == expected else "❌"
                print(f"{status} | {binary_str}₂ = {decimal}₁₀ | {description}")
            except ValueError:
                print(f"Ошибка: {binary_str} - недопустимые символы")


# Юнит тесты
class TestMultiple(unittest.TestCase):
    def setUp(self):
        self.checker = MultipleChecker()

    def test_basic_multiples(self):  # Тест базовых чисел, кратных 3
        test_cases = ['0', '11', '110', '1001', '1100', '1111']
        for binary_num in test_cases:
            # subTest позволяет запускать тест для каждого случая отдельно, если один случай упадет, остальные все равно выполнятся
            with self.subTest(binary_num=binary_num):
                self.assertTrue(
                    self.checker.is_multiple(binary_num),
                    f"Ожидалось, что {binary_num} будет кратно 3"
                )

    def test_basic_no_multiples(self):  # Тест базовых чисел, НЕ кратных 3
        test_cases = ['1', '10', '101', '1000', '1010', '1101']
        for binary_num in test_cases:
            with self.subTest(binary_num=binary_num):
                self.assertFalse(
                    self.checker.is_multiple(binary_num),
                    f"Ожидалось, что {binary_num} НЕ будет кратно 3"
                )

    def test_invalid_input(self):
        invalid_cases = ['', '2', '101a', '1 01', '1.01']
        for invalid_str in invalid_cases:
            with self.subTest(invalid_str=invalid_str):
                with self.assertRaises(ValueError):
                    self.checker.is_multiple(invalid_str)

    def test_find_in_text(self):
        test_text = """
        Вот несколько двоичных чисел: 101, 110, 111.
        Также есть некорректные: 102, 11a, 12.
        И число с лишними символами: 0b101.
        """
        found = self.checker.find_binary(test_text)
        expected = ['101', '110', '111']
        self.assertEqual(set(found), set(expected))

    def test_find_multiple(self):
        test_text = "Числа для теста: 11 101 110 1001 1010 1111"
        multiples = self.checker.find_multiples(test_text)
        expected = [('11', 3), ('110', 6), ('1001', 9), ('1111', 15), ]
        self.assertEqual(len(multiples), len(expected))
        for (found_bin, found_dec), (exp_bin, exp_dec) in zip(multiples, expected):
            self.assertEqual(found_bin, exp_bin)
            self.assertEqual(found_dec, exp_dec)

    def test_large_num(self):
        # 254 в двоичной - 11111110 (не кратно 3)
        self.assertFalse(self.checker.is_multiple('11111110'))
        # 252 в двоичной - 11111100 (кратно 3)
        self.assertTrue(self.checker.is_multiple('11111100'))

    def test_leading_zeros(self):
        # Тест чисел с ведущими нулями
        self.assertTrue(self.checker.is_multiple('000011'))  # 3
        self.assertTrue(self.checker.is_multiple('000110'))  # 6
        self.assertFalse(self.checker.is_multiple('000101'))  # 5

#Главная часть программы
def show_theory():
    theory_text = r"""
    ТЕОРИЯ
    Регулярные выражения (regex) - это мощный инструмент для:
    1. Поиска текста по шаблону
    2. Проверки формата данных
    3. Извлечения информации из текста
    4. Замены частей текста

    Основные символы:
    .     - один любой символ
    \d    - цифра (0-9)
    \w    - буква, цифра или _
    \s    - пробельный символ
    ^     - начало строки
    $     - конец строки
    *     - 0 или более раз
    +     - 1 или более раз
    ?     - 0 или 1 раз
    {n}   - ровно n раз
    [abc] - любой из символов a, b или c
    (a|b) - a ИЛИ b
    """
    print(theory_text)


def main():
    checker = MultipleChecker()
    print("\nЛабораторная работа №2: регулярные выражения")
    print("Проверка двоичных чисел, кратных 3")
    print("-" * 50)

    while True:
        print("\nГЛАВНОЕ МЕНЮ:")
        print("1.Интерактивная проверка чисел")
        print("2.Поиск чисел на веб-странице")
        print("3.Поиск чисел в файле")
        print("4.Демонстрационные примеры")
        print("5.Запуск unit-тестов")
        print("6.Теория и объяснение")
        print("7.Помощь по регулярным выражениям")
        print("0.Выход из программы")
        choice = input("\nВыберите действие (0-7): ").strip()

        if choice == '1':
            checker.interactive_mode()

        elif choice == '2':
            print("\nПоиск на веб-странице:")
            print("-" * 50)
            url = input("Введите URL страницы (например, https://example.com): ").strip()
            if url:
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url

                multiples = checker.check_web(url)
                if multiples:
                    print(f"\nНайдено {len(multiples)} чисел, кратных 3:")
                    for binary, decimal in multiples:
                        print(f"   • {binary}₂ = {decimal}₁₀")
                else:
                    print("\nЧисла кратные 3 не найдены")
            else:
                print("❌ URL не может быть пустым")

        elif choice == '3':
            print("\nПоиск в файле")
            print("-" * 50)
            file_path = input("Введите путь к файлу: ").strip()
            if file_path:
                multiples = checker.check_file(file_path)

                if multiples:
                    print(f"\nНайдено {len(multiples)} чисел кратных 3:")
                    for binary, decimal in multiples:
                        print(f"   • {binary}₂ = {decimal}₁₀")
                else:
                    print("\nЧисла кратные 3 не найдены или файл пуст")
            else:
                print("❌ Путь к файлу не может быть пустым")

        elif choice == '4':
            checker.demo_examples()

        elif choice == '5':
            print("\nЗапуск unit-тестов:")
            print("-" * 50)
            test_suite = unittest.TestLoader().loadTestsFromTestCase(TestMultiple)
            test_runner = unittest.TextTestRunner(verbosity=2)
            result = test_runner.run(test_suite)
            print(f"\nРЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
            print(f"   Всего тестов: {result.testsRun}")
            print(f"   Успешных: {result.testsRun - len(result.failures) - len(result.errors)}")
            if result.failures:
                print(f"   Провалено: {len(result.failures)}")
            if result.errors:
                print(f"   Ошибок: {len(result.errors)}")

        elif choice == '6':
            show_theory()
            checker.explain_regex()

        elif choice == '7':
            print("Помощь:")
            print("-" * 50)
            print("""
            Как пользоваться программой:
            1. Для проверки одного числа выберите пункт 1 → пункт 1.
               Введите двоичное число (только 0 и 1).
            2. Для проверки текста выберите пункт 1 → пункт 2.
               Введите текст, содержащий двоичные числа.
            3. Для проверки веб-страницы выберите пункт 2.
               Введите URL страницы (например: https://example.com).
            4. Для проверки файла выберите пункт 3.
               Введите путь к файлу (например: C:\\data.txt).
            5. Unit-тесты автоматически проверяют корректность работы
               программы. Используйте их для проверки своего кода.

            Что такое двоичное число?
            Двоичное число состоит только из цифр 0 и 1.
            Примеры: 0, 1, 10, 11, 100, 101, 110, 111, 1000.
            Каждая позиция в двоичном числе представляет степень двойки:
            1101₂ = 1×2³ + 1×2² + 0×2¹ + 1×2⁰ = 8 + 4 + 0 + 1 = 13₁₀

            Числа, кратные 3 в двоичной СС:
            0 (0), 11 (3), 110 (6), 1001 (9), 1100 (12), 1111 (15).
            """)

        elif choice == '0':
            print("\n" + "-" * 50)
            print("Спасибо за использование программы!")
            print("-" * 50)
            break
        else:
            print("Неверный выбор. Введите число от 0 до 7")
        input("\nНажмите Enter чтобы продолжить...")

# Точка входа
if __name__ == "__main__":
    main()
