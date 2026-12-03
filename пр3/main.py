"""
Главная точка входа для УВМ - объединяет ассемблер и интерпретатор
"""

import argparse
import json
from assembler import Assembler
from vm import VM


def main():
    parser = argparse.ArgumentParser(
        description='УВМ: Ассемблер и интерпретатор'
    )
    parser.add_argument(
        '--input', '-i', required=True,
        help='Путь к исходному файлу программы'
    )
    parser.add_argument(
        '--output', '-o', required=True,
        help='Путь к выходному бинарному файлу'
    )
    parser.add_argument(
        '--test', '-t', action='store_true',
        help='Режим тестирования'
    )
    parser.add_argument(
        '--dump', '-d', required=False,
        help='Путь к файлу дампа памяти (JSON)'
    )
    args = parser.parse_args()

    try:
        # Чтение исходного файла
        with open(args.input, 'r', encoding='utf-8') as f:
            program = f.read()

        # Ассемблирование
        ir = Assembler.translate(program)
        binary_code = Assembler.to_binary(ir)

        # Сохранение бинарного файла
        with open(args.output, 'wb') as f:
            f.write(binary_code)

        print(
            f"Программа ассемблирована: {args.output} "
            f"({len(binary_code)} байт)"
        )

        # Режим тестирования
        if args.test:
            print("\n=== Режим тестирования ===")
            Assembler.print_instructions(ir)

        # Выполнение на виртуальной машине
        vm = VM()
        vm.load_program(args.output)
        vm.run()

        # Дамп памяти
        if args.dump:
            vm.dump_memory(args.dump, 0, 1000)
            print(f"\nДамп памяти сохранен в {args.dump}")
        else:
            print('\nПамять после выполнения (первые 20 непустых ячеек):')
            count = 0
            for i, val in enumerate(vm.data_mem):
                if val != 0 and count < 20:
                    print(f"  [{i}] = {val}")
                    count += 1

    except FileNotFoundError as e:
        print(f"Ошибка: файл не найден - {e}")
    except ValueError as e:
        print(f"Ошибка: {e}")
    except Exception as e:
        print(f"Ошибка выполнения: {e}")


if __name__ == '__main__':
    main()
