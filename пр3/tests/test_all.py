"""
Тесты для УВМ (вариант 28)
"""
import sys
import os

# Добавляем путь к модулю src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.assembler import Assembler
from src.interpreter import VM


def test_load_const():
    """Тест команды загрузки константы"""
    # Тест из спецификации: A=1, B=88, C=319
    binary = Assembler.encode_load_const(88, 319)
    expected = bytes([0xC1, 0x02, 0xFC, 0x04, 0x00])

    assert binary == expected, f"Ожидалось {expected.hex()}, получено {binary.hex()}"

    # Проверка выполнения
    vm = VM()
    vm.execute(binary)
    assert vm.memory[319] == 88, f"Ожидалось memory[319]=88, получено {vm.memory[319]}"

    print("✓ test_load_const пройден")


def test_read():
    """Тест команды чтения из памяти"""
    # Тест из спецификации: A=2, B=127, C=636
    binary = Assembler.encode_read(127, 636)
    expected = bytes([0xFA, 0x03, 0x00, 0xF8, 0x04, 0x00])

    assert binary == expected, f"Ожидалось {expected.hex()}, получено {binary.hex()}"

    # Проверка выполнения
    vm = VM()
    vm.memory[127] = 500  # Адрес источника
    vm.memory[500] = 42   # Значение
    vm.execute(binary)
    assert vm.memory[636] == 42, f"Ожидалось memory[636]=42, получено {vm.memory[636]}"

    print("✓ test_read пройден")


def test_write():
    """Тест команды записи в память"""
    # Тест из спецификации: A=3, B=711, C=243
    binary = Assembler.encode_write(711, 243)
    expected = bytes([0x3B, 0x16, 0x00, 0xE6, 0x01, 0x00])

    assert binary == expected, f"Ожидалось {expected.hex()}, получено {binary.hex()}"

    # Проверка выполнения
    vm = VM()
    vm.memory[711] = 100  # Значение источника
    vm.memory[243] = 800  # Адрес назначения
    vm.execute(binary)
    assert vm.memory[800] == 100, f"Ожидалось memory[800]=100, получено {vm.memory[800]}"

    print("✓ test_write пройден")


def test_min():
    """Тест бинарной операции min()"""
    # Тест из спецификации: A=6, B=911, C=990, D=485, E=490
    binary = Assembler.encode_min(911, 990, 485, 490)
    expected = bytes([0x7E, 0x1C, 0x00, 0xBC, 0x87, 0xF2, 0x00, 0x40, 0x3D, 0x00, 0x00])

    assert binary == expected, f"Ожидалось {expected.hex()}, получено {binary.hex()}"

    # Проверка выполнения
    vm = VM()
    vm.memory[490] = 15      # Первый операнд
    vm.memory[911 + 990] = 25  # Второй операнд (с смещением)
    vm.execute(binary)
    assert vm.memory[485] == 15, f"Ожидалось memory[485]=15, получено {vm.memory[485]}"

    print("✓ test_min пройден")


def test_min_vectors():
    """Тестовая задача: поэлементное применение min() к двум векторам длины 9"""
    # Вектор A
    vec_a = [1, 4, 7, 2, 5, 9, 0, 8, 3]
    # Вектор B
    vec_b = [9, 3, 6, 2, 1, 7, 5, 0, 4]
    # Ожидаемый результат
    expected_c = [1, 3, 6, 2, 1, 7, 0, 0, 3]

    # Собираем программу
    program = []

    # Загружаем вектор A (адреса 100-108)
    for i, val in enumerate(vec_a):
        program.append(f"LOAD_CONST {val} {100 + i}")

    # Загружаем вектор B (адреса 200-208)
    for i, val in enumerate(vec_b):
        program.append(f"LOAD_CONST {val} {200 + i}")

    # Выполняем min() для каждой пары
    for i in range(9):
        program.append(f"MIN 100 {i} {300 + i} {200 + i}")

    source = '\n'.join(program)
    binary = Assembler.assemble(source)

    # Выполняем
    vm = VM()
    vm.execute(binary)

    # Проверяем результат
    for i in range(9):
        actual = vm.memory[300 + i]
        expected = expected_c[i]
        assert actual == expected, f"C[{i}]: ожидалось {expected}, получено {actual}"

    print("✓ test_min_vectors пройден")
    print(f"  A = {vec_a}")
    print(f"  B = {vec_b}")
    print(f"  C = {expected_c}")


def test_assembler_disassembler():
    """Тест ассемблера и дизассемблера"""
    source = """
    # Тестовая программа
    LOAD_CONST 100 500
    LOAD_CONST 200 600
    MIN 500 0 700 600
    """

    binary = Assembler.assemble(source)

    # Дизассемблируем
    offset = 0
    instructions = []
    while offset < len(binary):
        instr, size = Assembler.disassemble_instruction(binary, offset)
        if instr:
            instructions.append(instr)
            offset += size
        else:
            break

    assert len(instructions) == 3, f"Ожидалось 3 инструкции, получено {len(instructions)}"
    assert instructions[0] == "LOAD_CONST 100 500"
    assert instructions[1] == "LOAD_CONST 200 600"
    assert instructions[2] == "MIN 500 0 700 600"

    print("✓ test_assembler_disassembler пройден")


def run_all_tests():
    """Запуск всех тестов"""
    print("Запуск тестов УВМ (вариант 28)\n")

    tests = [
        test_load_const,
        test_read,
        test_write,
        test_min,
        test_min_vectors,
        test_assembler_disassembler,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} провален: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} ошибка: {e}")
            failed += 1

    print(f"\n{'='*50}")
    print(f"Результаты: {passed} пройдено, {failed} провалено")
    print(f"{'='*50}")

    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
