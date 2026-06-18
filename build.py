import PyInstaller.__main__
import os

PyInstaller.__main__.run([
    'status_light.py',
    '--onefile',
    '--windowed',
    '--name=AI状态灯',
    '--clean',
    '--noconfirm',
    f'--distpath={os.path.join(os.getcwd(), "dist")}',
    f'--workpath={os.path.join(os.getcwd(), "build")}',
    f'--specpath={os.getcwd()}',
])
