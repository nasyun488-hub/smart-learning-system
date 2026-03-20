#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR依赖一键安装脚本
简化数学错题诊断引擎的OCR配置步骤
"""

import os
import sys
import subprocess
import platform

def check_pip():
    """检查pip是否可用"""
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      capture_output=True, check=True)
        return True
    except:
        return False

def install_package(package_name):
    """安装Python包"""
    print(f"正在安装 {package_name}...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", package_name],
                      check=True)
        print(f"✓ {package_name} 安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {package_name} 安装失败: {e}")
        return False

def install_tesseract():
    """安装Tesseract OCR引擎"""
    system = platform.system()
    
    if system == "Linux":
        print("检测到Linux系统，尝试安装Tesseract...")
        try:
            # Ubuntu/Debian
            subprocess.run(["apt-get", "update"], check=True)
            subprocess.run(["apt-get", "install", "-y", "tesseract-ocr", "tesseract-ocr-chi-sim"],
                          check=True)
            print("✓ Tesseract OCR 安装成功")
            return True
        except:
            print("✗ 自动安装失败，请手动执行: sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim")
            return False
            
    elif system == "Darwin":  # macOS
        print("检测到macOS系统，尝试使用Homebrew安装Tesseract...")
        try:
            subprocess.run(["brew", "install", "tesseract"], check=True)
            print("✓ Tesseract OCR 安装成功")
            return True
        except:
            print("✗ 自动安装失败，请手动执行: brew install tesseract")
            return False
            
    elif system == "Windows":
        print("检测到Windows系统，请手动安装Tesseract:")
        print("1. 下载地址: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. 安装时勾选中文语言包")
        print("3. 将Tesseract安装目录添加到系统PATH环境变量")
        return False
        
    else:
        print(f"不支持的操作系统: {system}")
        return False

def download_chinese_language_pack():
    """下载中文语言包（如果需要）"""
    print("检查中文语言包...")
    try:
        # 尝试导入pytesseract并检查语言包
        import pytesseract
        # 获取可用语言
        langs = pytesseract.get_languages(config='')
        if 'chi_sim' in langs:
            print("✓ 中文语言包已安装")
            return True
        else:
            print("中文语言包未安装，尝试下载...")
            # 这里可以添加下载语言包的逻辑
            print("请从以下地址下载中文语言包:")
            print("https://github.com/tesseract-ocr/tessdata/blob/main/chi_sim.traineddata")
            print("下载后保存到: /usr/share/tesseract-ocr/5/tessdata/ (Linux) 或相应目录")
            return False
    except Exception as e:
        print(f"检查语言包失败: {e}")
        return False

def create_config_script():
    """创建配置检查脚本"""
    config_script = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    config_script += """
\"\"\"
OCR配置检查脚本
\"\"\"

import sys
import os

def check_ocr_config():
    \"\"\"检查OCR配置\"\"\"
    print(\"OCR配置检查报告\")
    print(\"=\" * 30)
    
    # 检查Python包
    packages = ['pytesseract', 'Pillow']
    for package in packages:
        try:
            __import__(package)
            print(f\"✓ {package} 已安装\")
        except ImportError:
            print(f\"✗ {package} 未安装\")
    
    # 检查Tesseract
    try:
        import pytesseract
        print(f\"✓ pytesseract 版本: {pytesseract.__version__}\")
        
        # 获取可用语言
        langs = pytesseract.get_languages(config='')
        print(f\"可用语言: {', '.join(langs)}\")
        
        if 'chi_sim' in langs:
            print(\"✓ 中文语言包已安装\")
        else:
            print(\"✗ 中文语言包未安装\")
            
    except Exception as e:
        print(f\"✗ Tesseract检查失败: {e}\")
    
    print(\"\\n配置建议:\")
    print(\"1. 确保tesseract命令在系统PATH中\")
    print(\"2. 如需中文识别，请安装chi_sim语言包\")
    print(\"3. 测试OCR: python test_ocr.py\")

if __name__ == \"__main__\":
    check_ocr_config()
"""
    
    script_path = "src/数学错题诊断引擎/check_ocr_config.py"
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(config_script)
    
    os.chmod(script_path, 0o755)
    print(f"✓ 配置检查脚本已创建: {script_path}")
    return script_path

def main():
    print("数学错题诊断引擎 - OCR依赖一键安装")
    print("=" * 50)
    
    # 检查pip
    if not check_pip():
        print("✗ pip不可用，请先安装pip")
        return False
    
    # 安装Python包
    packages = ["pytesseract", "Pillow", "requests"]
    success = True
    for package in packages:
        if not install_package(package):
            success = False
    
    # 安装Tesseract OCR引擎
    print("\n安装Tesseract OCR引擎...")
    tesseract_installed = install_tesseract()
    
    # 检查语言包
    print("\n检查语言包...")
    download_chinese_language_pack()
    
    # 创建配置脚本
    print("\n创建配置工具...")
    create_config_script()
    
    # 总结
    print("\n" + "=" * 50)
    print("安装完成摘要:")
    print("=" * 50)
    
    if success and tesseract_installed:
        print("✓ 所有依赖安装成功")
        print("✓ 请运行配置检查: python src/数学错题诊断引擎/check_ocr_config.py")
        print("✓ 测试OCR: python src/数学错题诊断引擎/test_ocr.py")
        return True
    else:
        print("⚠ 部分依赖安装失败，请根据上述提示手动安装")
        print("⚠ 完成后运行: python src/数学错题诊断引擎/check_ocr_config.py 验证配置")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)