"""Run in Kit Script Editor with a factory.usda stage already open."""

import asyncio
from pathlib import Path
import omni.usd
from pxr import Usd

SNAPSHOT = Path.home() / "Downloads" / "factory.usda"


async def watch():
    stamp = None
    while True:
        if SNAPSHOT.exists() and stamp != SNAPSHOT.stat().st_mtime_ns:
            stage = omni.usd.get_context().get_stage()
            src = Usd.Stage.Open(str(SNAPSHOT))
            if stage and src:
                src.Reload()
                for prim in src.Traverse():
                    if not prim.HasAttribute("machineId"):
                        continue
                    dst = stage.GetPrimAtPath(prim.GetPath())
                    if not dst:
                        continue
                    for name in ("temperature", "status", "primvars:displayColor"):
                        dst.GetAttribute(name).Set(prim.GetAttribute(name).Get())
                stamp = SNAPSHOT.stat().st_mtime_ns
        await asyncio.sleep(2)


factory_task = asyncio.ensure_future(watch())
