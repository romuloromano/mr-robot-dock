import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

DATA_DIR = Path(__file__).parent.parent / "data"
TASKS_FILE = DATA_DIR / "tasks.json"


def _load_tasks() -> List[Dict[str, Any]]:
    if not TASKS_FILE.exists():
        return []
    try:
        return json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _save_tasks(tasks: List[Dict[str, Any]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    TASKS_FILE.write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def list_tasks() -> List[Dict[str, Any]]:
    tasks = _load_tasks()
    # Pendentes primeiro, depois concluídas
    tasks.sort(key=lambda t: (bool(t.get("completed", False)), t.get("time") or "99:99"))
    return tasks


def add_task(title: str, category: str = "Geral", time_str: str = "") -> Dict[str, Any]:
    clean_title = (title or "").strip()
    if not clean_title:
        raise ValueError("O título da tarefa não pode estar vazio.")

    task = {
        "id": uuid.uuid4().hex[:8],
        "title": clean_title,
        "category": (category or "Geral").strip(),
        "time": (time_str or "").strip(),
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    tasks = _load_tasks()
    tasks.append(task)
    _save_tasks(tasks)
    return task


def toggle_task(task_id: str) -> bool:
    tasks = _load_tasks()
    for t in tasks:
        if t.get("id") == task_id:
            t["completed"] = not bool(t.get("completed", False))
            _save_tasks(tasks)
            return True
    return False


def delete_task(task_id: str) -> bool:
    tasks = _load_tasks()
    new_tasks = [t for t in tasks if t.get("id") != task_id]
    if len(new_tasks) == len(tasks):
        return False
    _save_tasks(new_tasks)
    return True