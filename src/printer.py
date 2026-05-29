from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from .models import WorkOrder
from .db import get_equipment, get_engineer

TEMPLATE_DIR = Path(__file__).parent.parent / "templates"
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "receipts"

def get_jinja_env():
    return Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))

def render_receipt(wo: WorkOrder) -> str:
    env = get_jinja_env()
    template = env.get_template("receipt.html")
    equipment = get_equipment(wo.equipment_id)
    engineer = get_engineer(wo.assigned_engineer_id) if wo.assigned_engineer_id else None
    return template.render(workorder=wo, equipment=equipment, engineer=engineer)

def save_receipt(wo: WorkOrder) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    html = render_receipt(wo)
    path = OUTPUT_DIR / f"receipt_{wo.id}.html"
    path.write_text(html, encoding="utf-8")
    return path