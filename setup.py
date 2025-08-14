import sys
from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but it might need fine-tuning.
build_exe_options = {"packages": ["os"], "excludes": ["tkinter"], "include_files": ["battery.png", "requirements.txt", "calibration_dialog.py", "config_dialog.py", "daq.py", "recorder.py", "reviewer.py"]}

# Base for GUI applications
base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(
    name="Cell Monitor",
    version="0.1",
    description="Cell Monitor Application",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "main.py",
            base=base,
            icon="battery.png",
            target_name="CellMonitor.exe"
        )
    ],
)
