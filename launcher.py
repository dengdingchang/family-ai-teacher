#!/usr/bin/env python3
"""爸爸老师 · 一键启动（小白版）

双击「启动爸爸老师.bat」后运行本脚本：
1. 在项目目录创建独立的 Python 环境（.venv），只装 Web 服务需要的轻量依赖；
2. 首次运行自动生成 .env 配置文件；
3. 启动服务，并在浏览器打开页面——没配置过 AI 服务时先进入图形化向导。

只用 Python 标准库，不依赖任何已安装的包。
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PORT = int(os.environ.get("APP_PORT", "8760"))
PIP_MIRRORS = [
    "https://pypi.tuna.tsinghua.edu.cn/simple",
    "",  # 空 = 官方 PyPI
]


def venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def requirements_stamp() -> Path:
    return VENV / ".requirements.sha256"


def ensure_venv() -> Path:
    py = venv_python()
    req = ROOT / "requirements.txt"
    digest = hashlib.sha256(req.read_bytes()).hexdigest() if req.exists() else ""
    if py.exists() and requirements_stamp().exists() \
            and requirements_stamp().read_text().strip() == digest:
        return py
    if not py.exists():
        print("第一次启动：正在准备运行环境（只需这一次）……")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    print("正在安装/更新所需的组件……")
    last_err: Exception | None = None
    for mirror in PIP_MIRRORS:
        cmd = [str(py), "-m", "pip", "install", "--disable-pip-version-check",
               "-r", str(req)]
        if mirror:
            cmd += ["-i", mirror]
        try:
            subprocess.run(cmd, check=True)
            last_err = None
            break
        except subprocess.CalledProcessError as exc:
            last_err = exc
            print("这个下载源不通，换下一个再试……")
    if last_err is not None:
        raise SystemExit(
            "组件安装失败：请检查网络后重新双击启动。如果公司/学校网络有限制，"
            "可以连手机热点再试一次。")
    requirements_stamp().write_text(digest)
    return py


def ensure_env_file() -> None:
    env = ROOT / ".env"
    if not env.exists():
        example = ROOT / ".env.example"
        if example.exists():
            env.write_bytes(example.read_bytes())
            print("已生成配置文件 .env（稍后在向导里填一次就行）")


def llm_configured() -> bool:
    env = ROOT / ".env"
    if not env.exists():
        return False
    for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip().startswith("LLM_API_KEY="):
            return bool(line.split("=", 1)[1].strip().strip("'\""))
    return False


def wait_and_open(url: str, timeout: float = 60.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(
                    f"http://127.0.0.1:{PORT}/health", timeout=2) as resp:
                if resp.status == 200:
                    print(f"已启动，正在打开浏览器：{url}")
                    try:
                        webbrowser.open(url)
                    except Exception:
                        pass
                    return
        except Exception:
            time.sleep(0.7)
    print(f"服务好像还没起来，请手动打开浏览器访问：{url}")


def main() -> int:
    if sys.version_info < (3, 11):
        print("需要 Python 3.11 或更高版本。请先到 python.org 安装 Python，"
              "安装时记得勾选 “Add Python to PATH”，然后再双击启动。")
        return 1
    py = ensure_venv()
    ensure_env_file()
    target = "/" if llm_configured() else "/firstrun"
    url = f"http://127.0.0.1:{PORT}{target}"
    print("爸爸老师启动中……（关闭这个窗口就会停止服务）")
    proc = subprocess.Popen(
        [str(py), "-m", "uvicorn", "app.main:app",
         "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=str(ROOT))
    try:
        wait_and_open(url)
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
