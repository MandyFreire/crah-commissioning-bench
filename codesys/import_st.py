# Imports plc/*.st into an open CODESYS project.
# In CODESYS: create a Standard project, then Tools > Scripting > Execute Script File.
# Runs in the CODESYS script engine (IronPython), not in normal Python.
from __future__ import print_function
import os
import re

folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plc")
app = projects.primary.active_application  # noqa: F821

ORDER = ["GVL_IO", "GVL_SIM", "FB_PI", "FB_CRAH", "FB_CRAH_Group", "PRG_CRAH", "PRG_PLANT"]
for name in ORDER:
    for old in app.find(name):
        old.remove()
    with open(os.path.join(folder, name + ".st")) as f:
        text = f.read()
    cut = text.rindex("END_VAR") + len("END_VAR")
    if name.startswith("GVL"):
        app.create_gvl(name).textual_declaration.replace(text[:cut])
        continue
    kind = PouType.FunctionBlock if re.match(r"\s*FUNCTION_BLOCK", text) else PouType.Program  # noqa: F821
    pou = app.create_pou(name, kind)
    pou.textual_declaration.replace(text[:cut])
    pou.textual_implementation.replace(text[cut:].strip())
    print("imported", name)

main = app.find("PLC_PRG")
if main:
    main[0].textual_implementation.replace("PRG_PLANT();\nPRG_CRAH();")
print("Set the MainTask interval to 100 ms, then build the application.")
