"""Run the built program on the Arabic pictures, on the Windows runner.

This is the whole chain: the module carried inside the program is unpacked beside it,
every file of it is checked against the sizes and SHA-256 in src/ocr_get.c, the
recognizer runs, and the text comes back. The text itself is printed beside what the
line says: what the recognizer gets wrong is the model's business, but a program that
cannot unpack its module, load it, or read Arabic at all is this build's, and so is a
line whose numbers came back missing.
"""
import glob
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # the console here is not UTF-8

EXE = os.path.join("build", "sniplite_arabic_portable_with_OCR_x64.exe")
PICTURES = sorted(glob.glob(os.path.join("ocr-arabic", "test-*.png")))

# what each picture says; the digit pictures are the ones this build is about
SAYS = {
    "test-24.png": "محمد السيد",
    "test-28.png": "مرحبا بكم في محل ملابس الاطفال",
    "test-32.png": "بينو كيدز",
    "test-digits-1.png": "سعر 300 جنيه",
    "test-digits-2.png": "السعر النهائي 1200 جنيه",
    "test-digits-3.png": "المقاس 4 سنوات",
    "test-digits-4.png": "موديل A12 سعر 300",
    "test-digits-5.png": "الكمية المتوفرة 12 قطعة",
    "test-digits-6.png": "الاجمالي 735 جنيه",
}
WANT_DIGITS = {"test-digits-%d.png" % i: n for i, n in
               [(1, "300"), (2, "1200"), (3, "4"), (4, "12"), (5, "12"), (6, "735")]}

if not os.path.exists(EXE):
    sys.exit("the program was not built: " + EXE)
if not PICTURES:
    sys.exit("no test pictures in ocr-arabic/")

arabic = lambda s: any(0x0600 <= ord(c) <= 0x06FF for c in s)
bad = 0
for picture in PICTURES:
    name = os.path.basename(picture)
    says = SAYS.get(name, "")
    run = subprocess.run([EXE, "--ocr-file", picture], capture_output=True)
    text = run.stdout.decode("utf-8", "replace").strip()
    print("--- %s: exit %d" % (picture, run.returncode))
    print("    says  %r" % says)
    print("    reads %r" % text)
    if run.returncode != 0:
        print("    FAILED: the program did not read it")
        bad += 1
    elif not arabic(text):
        print("    FAILED: no Arabic in the answer")
        bad += 1
    elif text == says:
        print("    ok: exactly")
    else:
        print("    ok: Arabic came back, but not the same characters")
    want = WANT_DIGITS.get(name)
    if want and not any(c.isdigit() for c in text):
        print("    FAILED: the numbers of this line are missing (%s)" % want)
        bad += 1

sys.exit(1 if bad else 0)
