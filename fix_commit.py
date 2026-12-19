import subprocess
import os

os.chdir(r"C:\Users\HONOR\Desktop\Курсовая\A58D~1\veb-prilojenie-dlya-turisticheskoi-firmy")

subprocess.run(["git", "add", "accounts/views.py"])
result = subprocess.run(
    ["git", "commit", "-m", "Fix: use CustomUserCreationForm for swapped User model"],
    capture_output=True,
    text=True,
    encoding="utf-8"
)
print("STDOUT:", result.stdout)
print("STDERR:", result.stderr)
print("Return code:", result.returncode)
