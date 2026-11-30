"""Единственият път към deliver/: CMYK + предпечатна проверка.
Употреба: python3 deliver.py ГОТОВ_PDF LANG HTML ИМЕ_НА_ФАЙЛА
Ако проверката не мине, файлът НЕ отива в deliver/ (остава в out/ с отчета) и кодът е 1."""
import sys, subprocess, shutil, os
src, L, html, name = sys.argv[1:5]
tmp = f'out/_pre_{name}'
subprocess.run(['python3', 'to_cmyk.py', src, tmp], check=True)
r = subprocess.run(['python3', 'preflight.py', tmp, L, html], capture_output=True, text=True)
rep = f'out/{name[:-4]}.preflight.md'; open(rep, 'w').write(r.stdout + r.stderr)
print(r.stdout)
if r.returncode != 0:
    print(f'НЕ МИНА - файлът не е предаден. Отчет: {rep}'); sys.exit(1)
shutil.move(tmp, f'deliver/{name}'); shutil.copy(rep, f'deliver/{name[:-4]}.preflight.md')
print(f'ПРЕДАДЕН: deliver/{name} + отчет')
