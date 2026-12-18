"""Rebuild and replay in a private disposable copy. Never overwrite a local build."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
from subprocess import run

HERE=Path(__file__).resolve().parent
def replay(refit=False):
    with TemporaryDirectory() as tmp:
        lab=Path(tmp)
        for folder in ('.','audit'):
            (lab/folder).mkdir(exist_ok=True)
            for path in (HERE/folder).iterdir():
                if path.is_file() and path.suffix in {'.py','.c','.json'}:
                    copyfile(path,lab/folder/path.name)
        run(['cc','-O2','-std=c11','counts.c','-o','counts'],cwd=lab,check=True)
        def check(program,*args):
            entry=Path(program)
            print('Checking',program,*args,flush=True)
            run([sys.executable,'-BS',entry.name,*args],cwd=lab/entry.parent,check=True)
        check('audit/check.py',str(lab/'counts'))
        check('nash.py')
        check('audit/nash.py','--mutations')
        check('security.py')
        check('audit/security.py')
        check('unique.py')
        check('policy.py')
        if refit:check('split.py')
        check('audit/deciles.py')
    print('PASS all certificate replays', '(including nine refits)' if refit else '')
if __name__=='__main__':
    if sys.argv[1:] not in ([],['--refit']):
        raise SystemExit('Usage: python3 -BS replay.py [--refit]')
    replay('--refit' in sys.argv)
