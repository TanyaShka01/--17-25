@echo off
REM Скрипт запуска УВМ (Windows)

echo ===================================
echo УВМ - Учебная Виртуальная Машина
echo Вариант 28
echo ===================================
echo.

REM Проверка Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Ошибка: Python не найден
    exit /b 1
)

echo Выберите действие:
echo 1. Запустить тесты
echo 2. Ассемблировать программу
echo 3. Выполнить бинарный файл
echo 4. Полный цикл (ассемблирование + выполнение)
echo.

set /p choice="Ваш выбор (1-4): "

if "%choice%"=="1" (
    echo.
    echo Запуск тестов...
    python tests\test_all.py
    goto end
)

if "%choice%"=="2" (
    set /p input="Входной файл (.asm): "
    set /p output="Выходной файл (.bin): "
    echo.
    echo Ассемблирование...
    python -m src.assembler %input% %output% --test
    goto end
)

if "%choice%"=="3" (
    set /p input="Входной файл (.bin): "
    set /p output="Выходной файл (.json): "
    echo.
    echo Выполнение...
    python -m src.interpreter %input% %output% --memory-range 0-1000
    goto end
)

if "%choice%"=="4" (
    set /p input="Входной файл (.asm): "
    set basename=%input:.asm=%
    echo.
    echo Ассемблирование...
    python -m src.assembler %input% %basename%.bin --test
    echo.
    echo Выполнение...
    python -m src.interpreter %basename%.bin %basename%.json --memory-range 0-1000
    echo.
    echo Содержимое памяти:
    type %basename%.json
    goto end
)

echo Неверный выбор

:end
echo.
pause
