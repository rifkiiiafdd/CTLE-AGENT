import subprocess

# Menjalankan ctle_calc.py dengan input redirect
input_data = "5\n1\n50\n20\n6\n1.0\n15.0\n0.9\n0.0\n"

# Run subprocess
process = subprocess.Popen(
    ['python', 'd:\\Campus\\Chipathon\\ctle_calc.py'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

stdout, stderr = process.communicate(input=input_data)

print("CLI STDOUT:")
print(stdout)
print("CLI STDERR:")
print(stderr)
