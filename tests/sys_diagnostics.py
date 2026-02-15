# 1. Check Python path
import sys
print("Python executable:", sys.executable)
print("Python path:", sys.path[:3])

# 2. Check if Flask exists
try:
    import flask
    print("✅ Flask found:", flask.__version__)
except ImportError:
    print("❌ Flask NOT installed in this env")

# 3. Pip list (Flask?)
import subprocess
result = subprocess.run([sys.executable, "-m", "pip", "list"], capture_output=True, text=True)
print("Flask in pip list?" if "Flask" in result.stdout else "❌ NO Flask")
