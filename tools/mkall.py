import zipfile,glob
with zipfile.ZipFile('/home/claude/nodong/final/노동법 교재 전체.zip','w',zipfile.ZIP_STORED) as o:
    for f in sorted(glob.glob('/home/claude/nodong/final/교재_r*.zip'))+['/home/claude/nodong/final/쪽지시험 1-26회차.zip']:
        with zipfile.ZipFile(f) as z:
            for n in z.namelist(): o.writestr(n,z.read(n))
