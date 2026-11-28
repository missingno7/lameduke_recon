"""Memoize immutable files in each private NT slot, through pinned wcc.compile_c."""
from pathlib import Path
import os
import shutil
from time import perf_counter

from core import LOCAL, Unit, WORK, omf, wcc, dump_json


class Stage:
    def __init__(self, src, include=()):
        self.source=Path(src).resolve()
        self.include=tuple(dict.fromkeys(Path(p).resolve() for p in include))

    def __enter__(self):
        root=LOCAL.stage
        stage,tmp=root/"s",root/"t"
        stage.mkdir(parents=True,exist_ok=True)
        tmp.mkdir(exist_ok=True)
        seen = getattr(LOCAL,"stage_files",None)
        if seen is None:
            seen = LOCAL.stage_files = {}
        if any(tmp.iterdir()):
            for file in tmp.iterdir():
                if not file.is_file():
                    raise ValueError(f"unexpected directory in private TMP: {file}")
                file.unlink()
        paths = {}
        for folder in (*reversed(self.include),self.source.parent):
            for file in folder.iterdir():
                if file.is_file() and file.suffix.lower() in (".h",".inc",".c"):
                    paths[file.name.lower()]=file
        if paths.get(self.source.name.lower())!=self.source:
            raise ValueError("source lost staging precedence")
        cache=seen.setdefault(root,{})
        for filename in cache.keys()-paths.keys():
            previous,_version=cache.pop(filename)
            (stage/previous.name).unlink(missing_ok=True)
        for filename,origin in paths.items():
            st=origin.stat()
            identity=(origin,(st.st_mtime_ns,st.st_size))
            prior=cache.get(filename)
            if prior!=identity or origin==self.source:
                if prior and prior[0].name!=origin.name:
                    (stage/prior[0].name).unlink(missing_ok=True)
                shutil.copyfile(origin,stage/origin.name)
                os.utime(stage/origin.name,(wcc.STAGE_MTIME,wcc.STAGE_MTIME))
                cache[filename]=identity
        output=stage/"out.obj"
        output.unlink(missing_ok=True)
        (stage/self.source.with_suffix(".err").name).unlink(missing_ok=True)
        return stage/self.source.name,output,tmp

    def __exit__(self,*args):
        return False


def install():
    wcc.staged=Stage


