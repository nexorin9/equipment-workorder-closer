import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List
from .models import WorkOrder, WorkOrderState, Equipment, Engineer

DB_PATH = Path(__file__).parent.parent / "data" / "workorders.db"

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dept TEXT NOT NULL,
            location TEXT,
            equipment_type TEXT,
            qr_code TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS engineers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            phone TEXT,
            available INTEGER DEFAULT 1
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS workorders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id INTEGER NOT NULL,
            reporter TEXT NOT NULL,
            reporter_dept TEXT NOT NULL,
            description TEXT,
            state TEXT NOT NULL,
            assigned_engineer_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_at TEXT,
            rating INTEGER,
            comment TEXT,
            FOREIGN KEY (equipment_id) REFERENCES equipment(id),
            FOREIGN KEY (assigned_engineer_id) REFERENCES engineers(id)
        )
    """)
    conn.commit()
    conn.close()

def create_workorder(wo: WorkOrder) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO workorders (equipment_id, reporter, reporter_dept, description, state, assigned_engineer_id, created_at, updated_at, completed_at, rating, comment)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (wo.equipment_id, wo.reporter, wo.reporter_dept, wo.description, wo.state.value, wo.assigned_engineer_id, wo.created_at.isoformat(), wo.updated_at.isoformat(), wo.completed_at.isoformat() if wo.completed_at else None, wo.rating, wo.comment))
    conn.commit()
    wo.id = cur.lastrowid
    conn.close()
    return wo.id

def get_workorder(wo_id: int) -> Optional[WorkOrder]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workorders WHERE id = ?", (wo_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return WorkOrder(
        id=row["id"],
        equipment_id=row["equipment_id"],
        reporter=row["reporter"],
        reporter_dept=row["reporter_dept"],
        description=row["description"],
        state=WorkOrderState(row["state"]),
        assigned_engineer_id=row["assigned_engineer_id"],
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
        completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        rating=row["rating"],
        comment=row["comment"]
    )

def update_workorder(wo: WorkOrder):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE workorders SET equipment_id=?, reporter=?, reporter_dept=?, description=?, state=?, assigned_engineer_id=?, updated_at=?, completed_at=?, rating=?, comment=?
        WHERE id=?
    """, (wo.equipment_id, wo.reporter, wo.reporter_dept, wo.description, wo.state.value, wo.assigned_engineer_id, wo.updated_at.isoformat(), wo.completed_at.isoformat() if wo.completed_at else None, wo.rating, wo.comment, wo.id))
    conn.commit()
    conn.close()

def list_workorders(state: Optional[WorkOrderState] = None) -> List[WorkOrder]:
    conn = get_conn()
    cur = conn.cursor()
    if state:
        cur.execute("SELECT * FROM workorders WHERE state = ? ORDER BY created_at DESC", (state.value,))
    else:
        cur.execute("SELECT * FROM workorders ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [WorkOrder(
        id=row["id"],
        equipment_id=row["equipment_id"],
        reporter=row["reporter"],
        reporter_dept=row["reporter_dept"],
        description=row["description"],
        state=WorkOrderState(row["state"]),
        assigned_engineer_id=row["assigned_engineer_id"],
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
        completed_at=datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
        rating=row["rating"],
        comment=row["comment"]
    ) for row in rows]

def create_equipment(eq: Equipment) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO equipment (name, dept, location, equipment_type, qr_code) VALUES (?, ?, ?, ?, ?)", (eq.name, eq.dept, eq.location, eq.equipment_type, eq.qr_code))
    conn.commit()
    eq.id = cur.lastrowid
    conn.close()
    return eq.id

def get_equipment(eq_id: int) -> Optional[Equipment]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM equipment WHERE id = ?", (eq_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return Equipment(id=row["id"], name=row["name"], dept=row["dept"], location=row["location"], equipment_type=row["equipment_type"], qr_code=row["qr_code"])

def list_equipment() -> List[Equipment]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM equipment")
    rows = cur.fetchall()
    conn.close()
    return [Equipment(id=row["id"], name=row["name"], dept=row["dept"], location=row["location"], equipment_type=row["equipment_type"], qr_code=row["qr_code"]) for row in rows]

def create_engineer(eng: Engineer) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO engineers (name, specialty, phone, available) VALUES (?, ?, ?, ?)", (eng.name, eng.specialty, eng.phone, 1 if eng.available else 0))
    conn.commit()
    eng.id = cur.lastrowid
    conn.close()
    return eng.id

def list_engineers(available_only: bool = False) -> List[Engineer]:
    conn = get_conn()
    cur = conn.cursor()
    if available_only:
        cur.execute("SELECT * FROM engineers WHERE available = 1")
    else:
        cur.execute("SELECT * FROM engineers")
    rows = cur.fetchall()
    conn.close()
    return [Engineer(id=row["id"], name=row["name"], specialty=row["specialty"], phone=row["phone"], available=bool(row["available"])) for row in rows]

def get_engineer(eng_id: int) -> Optional[Engineer]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM engineers WHERE id = ?", (eng_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return Engineer(id=row["id"], name=row["name"], specialty=row["specialty"], phone=row["phone"], available=bool(row["available"]))

def seed_demo_data():
    """初始化演示数据"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM equipment")
    if cur.fetchone()[0] > 0:
        conn.close()
        return
    # 设备
    demo_equipment = [
        ("CT机 #1", "放射科", "1号楼1层", "影像设备"),
        ("MRI机 #1", "放射科", "1号楼2层", "影像设备"),
        ("超声机 #3", "超声科", "2号楼1层", "超声设备"),
        ("心电监护仪 #5", "ICU", "3号楼4层", "监护设备"),
        ("呼吸机 #2", "ICU", "3号楼4层", "生命支持设备"),
        ("血液透析机 #1", "肾内科", "2号楼3层", "透析设备"),
        ("麻醉机 #1", "手术室", "3号楼5层", "手术设备"),
        ("输液泵 #10", "各科室", "各楼层", "护理设备"),
    ]
    for eq in demo_equipment:
        cur.execute("INSERT INTO equipment (name, dept, location, equipment_type, qr_code) VALUES (?, ?, ?, ?, '')", eq)
    # 工程师
    demo_engineers = [
        ("张工", "影像设备", "13800138001"),
        ("李工", "生命支持设备", "13800138002"),
        ("王工", "透析设备", "13800138003"),
        ("赵工", "手术设备", "13800138004"),
        ("陈工", "监护设备", "13800138005"),
        ("刘工", "护理设备", "13800138006"),
    ]
    for eng in demo_engineers:
        cur.execute("INSERT INTO engineers (name, specialty, phone, available) VALUES (?, ?, ?, 1)", eng)
    conn.commit()
    conn.close()