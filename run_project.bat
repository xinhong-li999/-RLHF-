@echo off
chcp 65001 >nul
echo 正在启动多模态标注项目...

REM 开启本地文件服务
set LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED=true

REM 优先使用完整路径启动
set LABEL_STUDIO_EXE=C:\Users\Administrator\AppData\Local\Python\pythoncore-3.14-64\Scripts\label-studio.exe

if exist "%LABEL_STUDIO_EXE%" (
    call "%LABEL_STUDIO_EXE%"
) else (
    REM 回退：尝试 PATH 中的 label-studio
    where label-studio >nul 2>&1
    if %errorlevel% equ 0 (
        label-studio
    ) else (
        echo [ERROR] 找不到 label-studio，请确认已安装。
        pause
        exit /b 1
    )
)
pause
