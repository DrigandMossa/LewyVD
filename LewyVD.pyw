"""Double-click launcher for Windows.

Windows runs a .pyw file with pythonw.exe, which shows no console window, so
double-clicking this opens the designer on its own.  The program itself lives in
lewy_vector_designer.py next to this file.
"""

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    from lewy_vector_designer import main

    main()
except Exception:
    # pythonw.exe has nowhere to print a traceback, so leave it on disk rather
    # than failing silently.  The usual cause is tkinter missing on Linux.
    with open(os.path.join(HERE, "LewyVD-error.log"), "w", encoding="utf-8") as fh:
        fh.write(traceback.format_exc())
    raise
