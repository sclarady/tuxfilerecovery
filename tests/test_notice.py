"""Clicks through the new-version notice. Needs a screen (or Xvfb). Uses throwaway settings and no internet."""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import time
import tkinter as tk
from pathlib import Path

os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()
APP = Path(__file__).resolve().parent.parent / "package/usr/bin/tux-file-recovery"
loader = importlib.machinery.SourceFileLoader("recovery", str(APP))
module = importlib.util.module_from_spec(importlib.util.spec_from_loader("recovery", loader))
loader.exec_module(module)
latest, said, opened = ["99.0"], [], []


def fetch():
    if not latest[0]:
        raise OSError("offline")
    return latest[0]


module.updates.fetch_latest = fetch
module.messagebox.showinfo = lambda title, text: said.append(text)
module.update_now.open_page = lambda: opened.append(module.update_now.PAGE)      # run from here, not from the .deb
root = tk.Tk()
app = module.App(root)


def wait(seconds=0.5):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.01)


def buttons():
    return {b["text"]: b for b in app.bar.winfo_children() if b.winfo_class() == "TButton"}


wait()
assert not app.bar.winfo_ismapped()
app.updates.look()
wait()
assert app.bar.winfo_ismapped() and "99.0" in app.news.get()
assert app.bar.winfo_y() < app.first.winfo_y()
if len(sys.argv) > 1:
    wait(1)
    os.system(f"import -window {root.winfo_id()} {sys.argv[1]}/t1.png")
buttons()["Download"].invoke()
assert opened == [module.updates.PAGE]
buttons()["Skip This Version"].invoke()
app.updates.look()
wait()
assert not app.bar.winfo_ismapped() and not said
for answer, words, shown in ((module.VERSION, "newest version", False), ("", "Couldn't check", False), ("99.1", "", True)):
    latest[0] = answer
    said.clear()
    app.updates.look(True)
    wait()
    assert app.bar.winfo_ismapped() == shown and (words in said[0] if words else not said), said
app.tell.set(False)
app.tell_updates()
wait(0.2)
assert not app.bar.winfo_ismapped() and not app.updates.on
root.destroy()
print("OK: the notice works")
