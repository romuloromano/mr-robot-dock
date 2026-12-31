import time
from typing import Dict, Any, List
import psutil

_last_net = None
_last_time = None


def _format_uptime(boot_time: float) -> str:
    elapsed = int(max(0, time.time() - boot_time))
    days, rem = divmod(elapsed, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, _ = divmod(rem, 60)
    if days > 0:
        return f"{days}d {hours:02d}h {minutes:02d}m"
    return f"{hours:02d}h {minutes:02d}m"


def _get_net_speed_kbps() -> Dict[str, float]:
    global _last_net, _last_time
    now = time.time()
    net = psutil.net_io_counters()
    if _last_net is None or _last_time is None:
        _last_net = net
        _last_time = now
        return {"down_kbps": 0.0, "up_kbps": 0.0}

    dt = max(0.001, now - _last_time)
    down_kbps = round((net.bytes_recv - _last_net.bytes_recv) / 1024 / dt, 1)
    up_kbps = round((net.bytes_sent - _last_net.bytes_sent) / 1024 / dt, 1)
    _last_net = net
    _last_time = now
    return {"down_kbps": max(0.0, down_kbps), "up_kbps": max(0.0, up_kbps)}


def _get_disks() -> List[Dict[str, Any]]:
    disks = []
    seen = set()
    for part in psutil.disk_partitions(all=False):
        if part.mountpoint in seen or "cdrom" in part.opts or not part.fstype:
            continue
        seen.add(part.mountpoint)
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks.append({
                "mount": part.mountpoint,
                "percent": usage.percent,
                "used_gb": round(usage.used / (1024 ** 3), 1),
                "total_gb": round(usage.total / (1024 ** 3), 1),
            })
        except PermissionError:
            continue
    return disks


def _get_top_processes(limit: int = 3) -> List[Dict[str, Any]]:
    procs = []
    for p in psutil.process_iter(["name", "memory_percent"]):
        try:
            info = p.info
            mem = info.get("memory_percent") or 0.0
            if info.get("name") and mem > 0.1:
                procs.append({"name": info["name"], "ram_percent": round(mem, 1)})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: x["ram_percent"], reverse=True)
    return procs[:limit]


def evaluate_alerts(data: Dict[str, Any]) -> List[str]:
    alerts = []
    if data["cpu_percent"] >= 85:
        alerts.append(f"CPU alta: {data['cpu_percent']}%")
    if data["ram"]["percent"] >= 85:
        alerts.append(f"RAM alta: {data['ram']['percent']}%")
    for d in data["disks"]:
        if d["percent"] >= 90:
            alerts.append(f"Disco {d['mount']} quase cheio ({d['percent']}%)")
    return alerts


def collect_telemetry() -> Dict[str, Any]:
    mem = psutil.virtual_memory()
    net = _get_net_speed_kbps()
    data = {
        "cpu_percent": psutil.cpu_percent(interval=None),
        "ram": {
            "percent": mem.percent,
            "used_gb": round(mem.used / (1024 ** 3), 1),
            "total_gb": round(mem.total / (1024 ** 3), 1),
        },
        "disks": _get_disks(),
        "network": net,
        "uptime": _format_uptime(psutil.boot_time()),
        "top_ram": _get_top_processes(3),
    }
    data["alerts"] = evaluate_alerts(data)
    return data