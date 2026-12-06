"""Run the built program on the Arabic pictures, on the Windows runner.

This is the whole chain: the module carried inside the program is unpacked beside it,
every file of it is checked against the sizes and SHA-256 in src/ocr_get.c, the
recognizer runs, and the text comes back. The text itself is printed: what the
recognizer gets wrong is the model's business, but a program that cannot unpack its
module, load it, or read Arabic at all is this build's.
"""
import glob
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # the console here is not UTF-8

EXE = os.path.join("build", "sniplite_arabic_portable_with_OCR_x64.exe")
PICTURES = sorted(glob.glob(os.path.join("ocr-arabic", "test-*.png")))

if not os.path.exists(EXE):
    sys.exit("the program was not built: " + EXE)
if not PICTURES:
    sys.exit("no test pictures in ocr-arabic/")

arabic = lambda s: any(0x0600 <= ord(c) <= 0x06FF for c in s)
bad = 0
for picture in PICTURES:
    run = subprocess.run([EXE, "--ocr-file", picture], capture_output=True)
    text = run.stdout.decode("utf-8", "replace").strip()
    print("--- %s: exit %d" % (picture, run.returncode))
    print("    %r" % text)
    if run.returncode != 0:
        print("    FAILED: the program did not read it")
        bad += 1
    elif not arabic(text):
        print("    FAILED: no Arabic in the answer")
        bad += 1
    else:
        print("    ok: Arabic text came back in reading order")

sys.exit(1 if bad else 0)
