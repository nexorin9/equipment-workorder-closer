import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from datetime import datetime
from .models import WorkOrder, WorkOrderState
from .state_machine import transition, can_transition, InvalidTransitionError, get_available_actions
from .db import (
    init_db, seed_demo_data, create_workorder, get_workorder, update_workorder,
    list_workorders, get_equipment, list_equipment, get_engineer, list_engineers
)
from .scanner import generate_qr_for_equipment, save_qr_to_file
from .printer import save_receipt

console = Console()

def state_color(state: str) -> str:
    colors = {
        "created": "yellow",
        "assigned": "cyan",
        "accepted": "blue",
        "in_progress": "magenta",
        "completed": "green",
        "evaluated": "bold green",
    }
    return colors.get(state, "white")

@click.group()
@click.pass_context
def cli(ctx):
    """医院设备维修工单闭环系统"""
    ctx.ensure_object(dict)
    init_db()
    seed_demo_data()

# ---------- equipment ----------
@cli.group("equipment")
def equipment():
    """设备管理"""

@equipment.command("list")
def equipment_list():
    """列出所有设备"""
    eqs = list_equipment()
    table = Table(title="设备列表")
    table.add_column("ID", style="cyan")
    table.add_column("名称", style="white")
    table.add_column("科室", style="yellow")
    table.add_column("位置", style="green")
    table.add_column("类型", style="magenta")
    for eq in eqs:
        table.add_row(str(eq.id), eq.name, eq.dept, eq.location or "-", eq.equipment_type or "-")
    console.print(table)

# ---------- engineer ----------
@cli.group("engineer")
def engineer():
    """工程师管理"""

@engineer.command("list")
@click.option("--available", is_flag=True, help="仅显示可接单的工程师")
def engineer_list(available):
    """列出所有工程师"""
    engineers = list_engineers(available_only=available)
    table = Table(title="工程师列表" + ("（可接单）" if available else ""))
    table.add_column("ID", style="cyan")
    table.add_column("姓名", style="white")
    table.add_column("专业", style="yellow")
    table.add_column("电话", style="green")
    table.add_column("状态", style="magenta")
    for eng in engineers:
        status = "[green]可用[/green]" if eng.available else "[red]忙碌[/red]"
        table.add_row(str(eng.id), eng.name, eng.specialty, eng.phone or "-", status)
    console.print(table)

# ---------- order ----------
@cli.group("order")
def order():
    """工单管理"""

@order.command("list")
@click.option("--state", type=str, help="按状态过滤")
def order_list(state):
    """列出工单"""
    state_filter = WorkOrderState(state) if state else None
    orders = list_workorders(state=state_filter)
    table = Table(title="工单列表" + (f"（{state}）" if state else ""))
    table.add_column("ID", style="cyan")
    table.add_column("设备ID", style="yellow")
    table.add_column("报修科室", style="white")
    table.add_column("报修人", style="green")
    table.add_column("状态", style="magenta")
    table.add_column("创建时间", style="blue")
    for wo in orders:
        table.add_row(
            str(wo.id),
            str(wo.equipment_id),
            wo.reporter_dept,
            wo.reporter,
            f"[{state_color(wo.state.value)}]{wo.state.value}[/{state_color(wo.state.value)}]",
            wo.created_at.strftime("%m-%d %H:%M")
        )
    console.print(table)

@order.command("show")
@click.argument("order_id", type=int)
def order_show(order_id):
    """查看工单详情"""
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    eq = get_equipment(wo.equipment_id)
    eng = get_engineer(wo.assigned_engineer_id) if wo.assigned_engineer_id else None
    actions = get_available_actions(wo.state)
    panel_content = f"""[cyan]工单 #{wo.id}[/cyan]
设备: {eq.name if eq else wo.equipment_id} ({eq.location if eq else '-'})
报修科室: {wo.reporter_dept}
报修人: {wo.reporter}
故障描述: {wo.description}
状态: [{state_color(wo.state.value)}]{wo.state.value}[/{state_color(wo.state.value)}]
工程师: {eng.name if eng else '待分配'} {eng.phone if eng else ''}
创建时间: {wo.created_at.strftime('%Y-%m-%d %H:%M')}
更新时间: {wo.updated_at.strftime('%Y-%m-%d %H:%M')}
可用操作: {', '.join(actions) if actions else '无'}"""
    console.print(Panel(panel_content, title=f"工单 #{wo.id} 详情"))

@order.command("report")
@click.option("--equipment-id", "equipment_id", type=int, required=True, help="设备ID")
@click.option("--reporter", type=str, required=True, help="报修人姓名")
@click.option("--dept", "reporter_dept", type=str, required=True, help="报修科室")
@click.option("--description", type=str, required=True, help="故障描述")
def order_report(equipment_id, reporter, reporter_dept, description):
    """报修设备"""
    eq = get_equipment(equipment_id)
    if not eq:
        console.print(f"[red]设备 {equipment_id} 不存在[/red]")
        return
    wo = WorkOrder(
        equipment_id=equipment_id,
        reporter=reporter,
        reporter_dept=reporter_dept,
        description=description,
        state=WorkOrderState.CREATED,
    )
    wo_id = create_workorder(wo)
    console.print(f"[green]工单 #{wo_id} 已创建，请等待派单[/green]")
    # 自动派单逻辑
    engineers = list_engineers(available_only=True)
    matching = [e for e in engineers if e.specialty == eq.equipment_type]
    if matching:
        eng = matching[0]
        wo.assigned_engineer_id = eng.id
        wo.state = WorkOrderState.ASSIGNED
        wo.updated_at = datetime.now()
        update_workorder(wo)
        console.print(f"[cyan]已自动派单给 {eng.name}（{eng.specialty}）[/cyan]")

@order.command("assign")
@click.argument("order_id", type=int)
@click.option("--engineer-id", type=int, required=True, help="工程师ID")
def order_assign(order_id, engineer_id):
    """派单"""
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    eng = get_engineer(engineer_id)
    if not eng:
        console.print(f"[red]工程师 {engineer_id} 不存在[/red]")
        return
    try:
        transition(wo, WorkOrderState.ASSIGNED)
        wo.assigned_engineer_id = engineer_id
        update_workorder(wo)
        console.print(f"[green]工单 #{order_id} 已派单给 {eng.name}[/green]")
    except InvalidTransitionError as e:
        console.print(f"[red]{e}[/red]")

@order.command("accept")
@click.argument("order_id", type=int)
def order_accept(order_id):
    """接单"""
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    try:
        transition(wo, WorkOrderState.ACCEPTED)
        update_workorder(wo)
        eng = get_engineer(wo.assigned_engineer_id) if wo.assigned_engineer_id else None
        console.print(f"[green]工单 #{order_id} 已接单{(' by ' + eng.name) if eng else ''}[/green]")
    except InvalidTransitionError as e:
        console.print(f"[red]{e}[/red]")

@order.command("start")
@click.argument("order_id", type=int)
def order_start(order_id):
    """开始维修"""
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    try:
        transition(wo, WorkOrderState.IN_PROGRESS)
        update_workorder(wo)
        console.print(f"[green]工单 #{order_id} 已开始维修[/green]")
    except InvalidTransitionError as e:
        console.print(f"[red]{e}[/red]")

@order.command("complete")
@click.argument("order_id", type=int)
def order_complete(order_id):
    """完工"""
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    try:
        transition(wo, WorkOrderState.COMPLETED)
        update_workorder(wo)
        console.print(f"[green]工单 #{order_id} 已完工，等待评价[/green]")
    except InvalidTransitionError as e:
        console.print(f"[red]{e}[/red]")

@order.command("evaluate")
@click.argument("order_id", type=int)
@click.option("--rating", type=int, required=True, help="评分 1-5")
@click.option("--comment", type=str, default="", help="评价备注")
def order_evaluate(order_id, rating, comment):
    """评价工单"""
    if rating < 1 or rating > 5:
        console.print("[red]评分必须在 1-5 之间[/red]")
        return
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    try:
        transition(wo, WorkOrderState.EVALUATED)
        wo.rating = rating
        wo.comment = comment
        update_workorder(wo)
        console.print(f"[green]工单 #{order_id} 已评价：{rating}星[/green]")
    except InvalidTransitionError as e:
        console.print(f"[red]{e}[/red]")

# ---------- qr ----------
@cli.group("qr")
def qr():
    """二维码管理"""

@qr.command("generate")
@click.option("--equipment-id", type=int, help="为指定设备生成二维码")
def qr_generate(equipment_id):
    """生成设备二维码"""
    from .scanner import generate_all_equipment_qrs
    if equipment_id:
        eq = get_equipment(equipment_id)
        if not eq:
            console.print(f"[red]设备 {equipment_id} 不存在[/red]")
            return
        qr = generate_qr_for_equipment(eq.id, eq.name)
        path = save_qr_to_file(qr, eq.id)
        console.print(f"[green]已生成二维码: {path}[/green]")
    else:
        generate_all_equipment_qrs()
        console.print("[green]已为所有设备生成二维码[/green]")

# ---------- receipt ----------
@cli.command("receipt")
@click.argument("order_id", type=int)
def receipt_generate(order_id):
    """生成工单回执"""
    wo = get_workorder(order_id)
    if not wo:
        console.print(f"[red]工单 {order_id} 不存在[/red]")
        return
    try:
        path = save_receipt(wo)
        console.print(f"[green]回执已生成: {path}[/green]")
    except Exception as e:
        console.print(f"[red]生成回执失败: {e}[/red]")

def main():
    cli(obj={})