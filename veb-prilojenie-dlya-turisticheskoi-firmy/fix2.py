import subprocess
import os

os.chdir(r"C:\Users\HONOR\Desktop\Курсовая\A58D~1\veb-prilojenie-dlya-turisticheskoi-firmy")

subprocess.run(["git", "add", "config/settings.py"])
result = subprocess.run(
    ["git", "commit", "-m", "Fix: LOGIN_REDIRECT_URL and LOGOUT_REDIRECT_URL use core:home"],
    capture_output=True,
    text=True,
    encoding="utf-8"
)
print("STDOUT:", result.stdout)
print("STDERR:", result.stderr)
print("Return code:", result.returncode)
