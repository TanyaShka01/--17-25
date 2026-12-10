import argparse
from assembler import Assembler
from vm import VM

MAX_PRINTED_CELLS = 20
DUMP_END = 1000


def build_parser() -> argparse.ArgumentParser:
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
    return parser


def assemble(args: argparse.Namespace) -> None:
    with open(args.input, 'r', encoding='utf-8') as f:
        program = f.read()

    ir = Assembler.translate(program)
    binary_code = Assembler.to_binary(ir)

    with open(args.output, 'wb') as f:
        f.write(binary_code)

    print(
        f"Программа ассемблирована: {args.output} "
        f"({len(binary_code)} байт)"
    )

    if args.test:
        print("\n=== Режим тестирования ===")
        Assembler.print_instructions(ir)


def report_memory(vm: VM, dump_path: str) -> None:
    """Сохраняет дамп памяти или печатает первые непустые ячейки."""
    if dump_path:
        vm.dump_memory(dump_path, 0, DUMP_END)
        print(f"\nДамп памяти сохранен в {dump_path}")
        return

    print(f'\nПамять после выполнения (первые {MAX_PRINTED_CELLS} '
          'непустых ячеек):')
    filled = [(i, val) for i, val in enumerate(vm.data_mem) if val != 0]
    for i, val in filled[:MAX_PRINTED_CELLS]:
        print(f"  [{i}] = {val}")


def main():
    args = build_parser().parse_args()

    try:
        assemble(args)
        vm = VM()
        vm.load_program(args.output)
        vm.run()
        report_memory(vm, args.dump)
    except FileNotFoundError as e:
        print(f"Ошибка: файл не найден - {e}")
    except ValueError as e:
        print(f"Ошибка: {e}")
    except Exception as e:
        print(f"Ошибка выполнения: {e}")


if __name__ == '__main__':
    main()
