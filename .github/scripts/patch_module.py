"""Point src/ocr_get.c at the module this build carries.

The program takes a module zip apart file by file and checks each one against the
name, size and SHA-256 written in kParts; the portable program that carries the
module inside itself goes through the same check. The Arabic build replaces the
recognizer and adds a second one that reads the numbers it steps over, so those eight
entries have to name the files that are really there,
and MODULE_BYTES has to be the size of the zip published beside the program.
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OCR = os.path.join(ROOT, "build", "ocr")
ZIP = os.path.join(ROOT, "build", "sniplite_ocr.zip")
REPO = os.environ.get("FORK_REPO", "binotrade4/sniplite")
TAG = os.environ.get("MODULE_TAG", "ocr-arabic-2")

# in the order the zip holds them: msvcp140.dll is last of the runtime files on purpose
PARTS = [
    "PP-OCRv6_det_tiny.onnx",
    "arabic_PP-OCRv5_rec_mobile.onnx",
    "PP-OCRv6_rec_num.onnx",
    "onnxruntime.dll",
    "vcruntime140.dll",
    "vcruntime140_1.dll",
    "msvcp140_1.dll",
    "msvcp140.dll",
]

entries = []
for name in PARTS:
    path = os.path.join(OCR, name)
    with open(path, "rb") as f:
        data = f.read()
    digest = hashlib.sha256(data).hexdigest()
    byte = ["0x" + digest[i:i + 2] for i in range(0, 64, 2)]
    entries.append('    {L"%s", %du,\n     {%s,\n      %s}}'
                   % (name, len(data), ", ".join(byte[:16]), ", ".join(byte[16:])))

block = "static const Part kParts[] = {\n" + ",\n".join(entries) + ",\n};"

src_path = os.path.join(ROOT, "src", "ocr_get.c")
src = open(src_path, encoding="utf-8").read()

new, n = re.subn(r"static const Part kParts\[\] = \{.*?\n\};", block, src, count=1, flags=re.S)
if n != 1:
    sys.exit("kParts not found in src/ocr_get.c")

zip_bytes = os.path.getsize(ZIP)

new, n1 = re.subn(r'#define MODULE_TAG [^\n]*',
                  '#define MODULE_TAG L"/%s/releases/download/%s/"' % (REPO, TAG), new, count=1)
new, n2 = re.subn(r'#define MODULE_BYTES \d+u', '#define MODULE_BYTES %du' % zip_bytes, new, count=1)
if n1 != 1 or n2 != 1:
    sys.exit("MODULE_TAG or MODULE_BYTES not found in src/ocr_get.c")

open(src_path, "w", encoding="utf-8", newline="").write(new)
print("kParts: %d parts, module %d bytes, tag %s" % (len(PARTS), zip_bytes, TAG))
