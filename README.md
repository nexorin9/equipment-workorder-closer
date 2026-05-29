# equipment-workorder-closer

医院设备维修工单闭环系统

## 功能

- 扫码报修：生成设备二维码，扫码即可发起报修
- 自动派单：根据设备类型自动分配对应工程师
- 进度可见：工单状态实时追踪，科室可查
- 完工评价：报修科室可对维修结果评价
- 打印回执：支持导出维修回执单供签字存档

## 技术栈

- Python 3.10+
- Rich（CLI彩色界面）
- SQLite（工单持久化）
- qrcode（二维码生成）
- Jinja2（打印模板）

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
python -m src.main --help
```

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |