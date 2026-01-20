@echo off
REM Script to run tests with coverage reporting on Windows
REM Usage: run_tests_with_coverage.bat

echo Running tests with coverage...
echo.

cd /d "%~dp0"

REM Run tests with coverage
pytest --cov=app --cov-report=term-missing --cov-report=html --cov-report=xml --cov-branch --cov-fail-under=80 -v

REM Check exit code
if %ERRORLEVEL% EQU 0 (
    echo.
    echo All tests passed with coverage ^>= 80%%
    echo.
    echo Coverage reports generated:
    echo    - Terminal: Shown above
    echo    - HTML: htmlcov\index.html
    echo    - XML: coverage.xml
    echo.
    echo Open HTML report:
    echo    start htmlcov\index.html
) else (
    echo.
    echo Tests failed or coverage below 80%%
    exit /b 1
)

