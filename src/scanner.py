import qrcode
from pathlib import Path
from typing import Optional

QR_DIR = Path(__file__).parent.parent / "data" / "qrcodes"

def generate_qr_for_equipment(equipment_id: int, equipment_name: str = "") -> qrcode.QRCode:
    qr_data = f"workorder://report?equipment_id={equipment_id}"
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
    qr.add_data(qr_data)
    qr.make(fit=True)
    return qr

def save_qr_to_file(qr: qrcode.QRCode, equipment_id: int) -> Path:
    QR_DIR.mkdir(parents=True, exist_ok=True)
    img = qr.make_image(fill_color="black", back_color="white")
    path = QR_DIR / f"equipment_{equipment_id}.png"
    img.save(path)
    return path

def parse_qr_data(qr_content: str) -> Optional[dict]:
    if not qr_content.startswith("workorder://"):
        return None
    parts = qr_content.split("?")
    if len(parts) < 2:
        return None
    params = dict(p.split("=") for p in parts[1].split("&") if "=" in p)
    return {"equipment_id": int(params.get("equipment_id", 0))}

def generate_all_equipment_qrs():
    from .db import list_equipment
    equipment_list = list_equipment()
    for eq in equipment_list:
        qr = generate_qr_for_equipment(eq.id, eq.name)
        path = save_qr_to_file(qr, eq.id)
        print(f"Generated QR for {eq.name} (ID={eq.id}): {path}")