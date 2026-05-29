# equipment-workorder-closer

Hospital Equipment Maintenance Work Order Closed-Loop System

## Features

- Scan to Repair: Generate QR codes for equipment; scan to initiate repair requests
- Auto Dispatch: Automatically assign engineers based on equipment type
- Progress Tracking: Real-time work order status tracking, viewable by department
- Completion Review: Repair requesting department can rate the repair results
- Print Receipt: Support exporting maintenance receipts for signature and archiving

## Tech Stack

- Python 3.10+
- Rich (CLI colorful interface)
- SQLite (work order persistence)
- qrcode (QR code generation)
- Jinja2 (print templates)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m src.main --help
```

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
