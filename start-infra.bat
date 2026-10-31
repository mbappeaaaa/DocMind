@echo off
REM ============================================
REM DocMind 本地基础设施一键启动（幂等，已在运行则跳过）
REM 前提：MySQL 已作为 Windows 服务运行（3306）
REM ============================================

netstat -ano | findstr "LISTENING" | findstr ":6379" >nul
if errorlevel 1 (
    start "docmind-redis" /min "E:\HD\08Redis\Redis-5.0.14.1\redis-server.exe" "E:\HD\08Redis\Redis-5.0.14.1\redis.windows.conf"
    echo [OK] Redis started on 6379
) else (
    echo [SKIP] Redis already running on 6379
)

netstat -ano | findstr "LISTENING" | findstr ":9000" >nul
if errorlevel 1 (
    start "docmind-minio" /min "E:\HD\18MusicRecommandationProject\minio\bin\minio.exe" server "E:\HD\18MusicRecommandationProject\minio\data" --address :9000 --console-address :9001
    echo [OK] MinIO started on 9000/9001
) else (
    echo [SKIP] MinIO already running on 9000
)

echo Done.
