#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WebSocket 服务器智能启动脚本

功能：
1. 检查端口 8765 是否被占用
2. 如果被占用，自动查找并终止占用进程
3. 激活虚拟环境并启动服务器
4. 提供友好的用户反馈

跨平台支持：Windows、Linux、macOS
"""

import os
import sys
import subprocess
import time
import psutil
import socket
import platform

# 服务器配置
HOST = "localhost"
PORT = 8765
VENV_PATH = ".venv"
SERVER_SCRIPT = "server.py"

def get_system_info():
    """获取系统信息"""
    return {
        'os': platform.system(),
        'python': sys.version.split()[0],
        'platform': platform.platform()
    }

def is_port_in_use(port):
    """检查端口是否被占用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex(('localhost', port))
            return result == 0
    except Exception:
        return False

def find_processes_using_port(port):
    """查找使用指定端口的进程"""
    processes = []

    try:
        for conn in psutil.net_connections():
            if conn.laddr.port == port:
                try:
                    process = psutil.Process(conn.pid)
                    processes.append({
                        'pid': conn.pid,
                        'name': process.name(),
                        'cmdline': ' '.join(process.cmdline()),
                        'create_time': process.create_time()
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    processes.append({
                        'pid': conn.pid,
                        'name': 'Unknown',
                        'cmdline': 'Unknown process',
                        'create_time': 0
                    })
    except Exception as e:
        print(f"⚠️  查找进程时出错: {e}")

    return processes

def kill_process(pid):
    """终止指定 PID 的进程"""
    try:
        process = psutil.Process(pid)

        # 优雅地终止进程
        process.terminate()

        # 等待进程终止
        try:
            process.wait(timeout=5)
            print(f"OK: Process {pid} terminated gracefully")
            return True
        except psutil.TimeoutExpired:
            # 如果优雅终止失败，强制终止
            process.kill()
            print(f"OK: Process {pid} terminated forcefully")
            return True

    except psutil.NoSuchProcess:
        print(f"INFO: Process {pid} does not exist or already terminated")
        return True
    except psutil.AccessDenied:
        print(f"ERROR: No permission to terminate process {pid}")
        return False
    except Exception as e:
        print(f"ERROR: Failed to terminate process {pid}: {e}")
        return False

def check_virtual_environment():
    """检查虚拟环境是否存在"""
    venv_scripts = ""

    system = platform.system()
    if system == "Windows":
        venv_scripts = os.path.join(VENV_PATH, "Scripts")
    else:
        venv_scripts = os.path.join(VENV_PATH, "bin")

    python_exe = os.path.join(venv_scripts, "python")
    if system == "Windows":
        python_exe += ".exe"

    return os.path.exists(venv_scripts) and os.path.exists(python_exe), python_exe

def start_server_process(python_exe):
    """启动服务器进程"""
    try:
        print(f"Starting WebSocket server...")
        print(f"   Address: ws://{HOST}:{PORT}")
        print(f"   Script: {SERVER_SCRIPT}")
        print(f"   Python: {python_exe}")
        print()

        # 启动服务器进程
        process = subprocess.Popen(
            [python_exe, SERVER_SCRIPT],
            cwd=os.getcwd(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )

        print(f"OK: Server started (PID: {process.pid})")
        print("Server output:")
        print("-" * 50)

        # 实时显示服务器输出
        try:
            for line in process.stdout:
                print(line.rstrip())
        except KeyboardInterrupt:
            print("\nReceived interrupt signal, stopping server...")
            process.terminate()
            try:
                process.wait(timeout=5)
                print("OK: Server stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                print("OK: Server force stopped")

        return process

    except Exception as e:
        print(f"ERROR: Failed to start server: {e}")
        return None

def main():
    """主函数"""
    # 设置控制台编码
    if platform.system() == "Windows":
        try:
            os.system('chcp 65001 >nul 2>&1')
        except:
            pass

    print("WebSocket Server Smart Launcher")
    print("=" * 50)

    # 显示系统信息
    info = get_system_info()
    print(f"System: {info['os']} {info['python']}")
    print(f"Platform: {info['platform']}")
    print()

    # 检查虚拟环境
    print("Checking virtual environment...")
    venv_ok, python_exe = check_virtual_environment()

    if not venv_ok:
        print(f"ERROR: Virtual environment not found or damaged: {VENV_PATH}")
        print("Please run the following commands first:")
        print(f"   python -m venv {VENV_PATH}")
        print(f"   {VENV_PATH}\\Scripts\\activate  # Windows")
        print(f"   source {VENV_PATH}/bin/activate  # Linux/macOS")
        return False

    print(f"OK: Virtual environment is ready: {python_exe}")
    print()

    # 检查服务器脚本
    print("Checking server script...")
    if not os.path.exists(SERVER_SCRIPT):
        print(f"ERROR: Server script not found: {SERVER_SCRIPT}")
        return False

    print(f"OK: Server script found: {SERVER_SCRIPT}")
    print()

    # 检查端口占用
    print(f"Checking port {PORT} usage...")
    if is_port_in_use(PORT):
        print(f"WARN: Port {PORT} is in use, finding processes...")

        processes = find_processes_using_port(PORT)

        if not processes:
            print("INFO: Cannot find processes using the port")
        else:
            print(f"Found {len(processes)} processes using port {PORT}:")
            for i, proc in enumerate(processes, 1):
                print(f"   {i}. PID: {proc['pid']}, Name: {proc['name']}")
                if proc['cmdline'] != 'Unknown process':
                    print(f"      Command: {proc['cmdline'][:80]}...")

            print()
            print("Terminating processes...")

            killed_count = 0
            for proc in processes:
                if kill_process(proc['pid']):
                    killed_count += 1
                time.sleep(0.5)  # 等待进程终止

            print(f"OK: Terminated {killed_count}/{len(processes)} processes")

            # 等待端口释放
            print("Waiting for port to be released...")
            max_wait = 10
            for i in range(max_wait):
                if not is_port_in_use(PORT):
                    print(f"OK: Port {PORT} is now free")
                    break
                time.sleep(1)
                print(f"   Waiting... ({i+1}/{max_wait})")
            else:
                print(f"ERROR: Port {PORT} is still in use, please handle manually")
                return False
    else:
        print(f"OK: Port {PORT} is available")

    print()
    print("Starting server...")
    print("-" * 50)

    # 启动服务器
    server_process = start_server_process(python_exe)

    if server_process:
        print(f"\nServer process ended (exit code: {server_process.returncode})")
        return True
    else:
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nUser interrupted the operation")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error occurred: {e}")
        import traceback
        print("Detailed error information:")
        traceback.print_exc()
        sys.exit(1)