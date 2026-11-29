"""Four foreground DOSBox-X sessions per selected workspace; Windows releases locks on exit."""
import contextlib,msvcrt,os,time
from layout import W
@contextlib.contextmanager
def slot(count=1):
    if count not in (1,2):raise ValueError(count)
    directory=W/"slots";directory.mkdir(exist_ok=True,parents=True)
    while True:
        held=[]
        try:
            for i in range(4):
                f=(directory/str(i)).open("a+b")
                if not f.seek(0,2):f.write(b"0");f.flush()
                f.seek(0)
                try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
                except OSError:f.close();continue
                held.append(f)
                if len(held)==count:
                    yield
                    return
        finally:
            for f in held:
                f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1);f.close()
        time.sleep(.25)
