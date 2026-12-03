import os
H = os.path.expandvars("$TMPDIR/mock-listen/")
exec(open(H + "build.py").read())
exec(open(H + "index2.py").read())
exec(open(H + "chapter2.py").read()) if os.path.exists(H + "chapter2.py") else None
build_index2()
build_chapter()
print("ok")
