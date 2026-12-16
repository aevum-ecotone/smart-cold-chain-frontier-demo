#!/usr/bin/env python3
"""Make reproducible per-skill ZIPs for Agent Builder Configure → Skills → Add."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
R=Path(__file__).resolve().parents[1]/'agent'
for name in ('temperature-risk','batch-trace'):
    data=(R/'skills'/name/'SKILL.md').read_bytes()
    output=R/'packages'/f'{name}.zip';output.parent.mkdir(parents=True,exist_ok=True)
    info=ZipInfo('SKILL.md',date_time=(2026,1,1,0,0,0));info.compress_type=ZIP_DEFLATED
    with ZipFile(output,'w') as z:z.writestr(info,data)
    print(output)
