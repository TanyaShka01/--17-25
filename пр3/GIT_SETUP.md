# Инструкция по инициализации Git-репозитория

## Установка Git

Если Git не установлен, скачайте и установите с официального сайта:
https://git-scm.com/download/win

## Инициализация репозитория

После установки Git выполните следующие команды в корневой директории проекта:

```bash
# Инициализация репозитория
git init

# Настройка пользователя (если еще не настроено)
git config user.name "Ваше Имя"
git config user.email "your.email@example.com"

# Этап 1: Перевод программы в промежуточное представление
git add src/assembler.py tests/test_all.py README.md .gitignore
git commit -m "feat(stage1): implement assembler and IR translation

- Add assembler with support for all 4 UVM commands
- Implement human-readable assembly language parser
- Add IR translator with field extraction
- Create comprehensive tests for all instructions
- Document assembly language syntax in README"

# Этап 2: Формирование машинного кода
git add src/assembler.py examples/
git commit -m "feat(stage2): implement binary code generation

- Add binary encoder for all instruction types
- Implement byte-level packing with correct bit fields
- Add test mode with hex output
- Create example programs matching specification tests
- Verify binary output matches expected byte sequences"

# Этап 3: Интерпретатор и операции с памятью
git add src/interpreter.py src/__init__.py
git commit -m "feat(stage3): implement interpreter and memory operations

- Create VM with array-based memory model
- Implement instruction fetch-decode-execute cycle
- Add all 4 instruction handlers (LOAD_CONST, READ, WRITE, MIN)
- Support JSON memory dump with configurable range
- Add command-line interface for interpreter"

# Этап 4: Реализация АЛУ
git add src/interpreter.py tests/test_all.py
git commit -m "feat(stage4): implement MIN operation

- Add min() ALU operation with offset addressing
- Create test program demonstrating correctness
- Verify results stored in memory correctly"

# Этап 5: Выполнение тестовой задачи
git add examples/test_min_vectors.asm tests/test_all.py
git commit -m "feat(stage5): complete test task with vector min

- Implement element-wise min() over two vectors of length 9
- Store results in second vector
- Create additional example programs
- Verify memory dump matches requirements"

# Финальные улучшения качества кода
git add src/assembler.py src/interpreter.py assembler.py vm.py
git commit -m "refactor: improve code quality and fix violations

- Extract magic numbers into named constants
- Split long functions into smaller helpers
- Reduce cyclomatic complexity
- Add proper docstrings throughout
- Follow PEP8 naming conventions"

# Добавление скриптов запуска
git add run.sh run.bat Makefile
git commit -m "build: add build and run scripts

- Add run.sh for Linux/macOS
- Add run.bat for Windows
- Add Makefile with common tasks
- Support all execution modes (test, assemble, run, all)"

# Финальный коммит
git add .
git commit -m "docs: finalize documentation and project structure

- Complete README with full documentation
- Add usage examples
- Document all commands and options
- Add git setup instructions"
```

## Проверка истории коммитов

После выполнения команд проверьте историю:

```bash
git log --oneline
```

Вы должны увидеть коммиты для всех этапов с соблюдением Conventional Commits.

## Формат коммитов

Используется формат Conventional Commits:
- `feat(scope):` - новая функциональность
- `fix(scope):` - исправление ошибок
- `refactor:` - рефакторинг кода
- `docs:` - документация
- `build:` - сборка и инфраструктура
- `test:` - тесты
