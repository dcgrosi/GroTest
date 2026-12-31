"""Selbstprüfer-Gegenproben ausschließlich in temporären Kopien."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parent

def tests():
    n=0
    for fall in ("manipuliert","fehlend","zusatzdatei","symlink","pfadflucht"):
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td)/"Module"
            shutil.copytree(ROOT,root)
            if fall=="manipuliert": (root/"Einzelmodule/fragen.py").write_text("# Teständerung\n",encoding="utf-8")
            elif fall=="fehlend": (root/"Einzelmodule/fragen.py").unlink()
            elif fall=="zusatzdatei": (root/"nicht-freigegeben.txt").write_text("Test",encoding="utf-8")
            elif fall=="symlink":
                try: (root/"fremd.txt").symlink_to(pathlib.Path(td),target_is_directory=True)
                except OSError as exc: raise RuntimeError("Verknüpfungsprobe auf diesem System nicht ausführbar") from exc
            else:
                m=root/"Pruefmanifest.json"
                d=json.loads(m.read_text(encoding="utf-8"))
                d["dateien"][0]["pfad"]="../fremd"
                m.write_text(json.dumps(d),encoding="utf-8")
            r=subprocess.run([sys.executable,str(root/"Selbstpruefer.py")],capture_output=True,text=True,timeout=10)
            if r.returncode==0 or "STOPP" not in r.stderr or "PASS | werkstatt" in r.stdout:
                raise AssertionError(fall)
            n+=1
            print("PASS | "+fall)
    print(f"{n} PASS / 0 FAIL")

if __name__=="__main__":
    tests()
