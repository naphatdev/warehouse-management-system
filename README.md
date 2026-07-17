# 🏭 Warehouse Management System

A desktop application for managing warehouse operations — suppliers, customers,
employees, products, and storage locations — with full inbound/outbound stock
tracking backed by SQLite. Built with a modern themed Tkinter UI.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-4B8BBE)
![ttkbootstrap](https://img.shields.io/badge/ttkbootstrap-Theme-5A2D82)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

---

## ✨ Features

- **Master data management (CRUD)** for Suppliers, Customers, Employees, Products & Storage Locations
- **Inbound / Outbound stock records** with line-item detail (quantity & unit price per product)
- **Activity Log** that audits every add / update / delete action with timestamps
- **Modern themed desktop UI** (ttkbootstrap) with a master–detail layout: form on the left, live data table on the right
- **Bulk data seeding script** that generates 2,500+ realistic Thai sample records with valid foreign-key relationships

---

## 🧱 Data Model

| Table | Description |
|---|---|
| `Supplier` | ผู้จัดหาสินค้า (name, address, phone, email, contact) |
| `Customer` | ลูกค้า (บริษัท / บุคคล) |
| `Employee` | พนักงานคลัง + ตำแหน่ง |
| `Product` | สินค้า (หมวดหมู่, หน่วย, น้ำหนัก, ราคา) |
| `Location` | ตำแหน่งจัดเก็บ (โซน / ชั้นวาง + ความจุ) |
| `Inbound` / `InboundDetail` | ใบรับสินค้าเข้าคลัง + รายการสินค้า |
| `Outbound` / `OutboundDetail` | ใบจ่ายสินค้าออก + รายการสินค้า |
| `ActivityLog` | บันทึกกิจกรรมการเปลี่ยนแปลงข้อมูล |

---

## 🚀 Getting Started

### Requirements
- Python 3.10+
- `ttkbootstrap`

```bash
pip install ttkbootstrap
```

### Run the app
```bash
python project.py
```
On first run the app auto-creates `warehouse.db` and all tables.

### Load sample data (optional)
```bash
python seed_data.py --reset     # wipe & regenerate 2,500+ demo rows
python seed_data.py             # append to existing data
```

You can adjust the volumes (`N_SUPPLIER`, `N_INBOUND`, …) at the top of
[`seed_data.py`](seed_data.py).

---

## 📂 Project Structure

```
.
├── project.py       # Main application (GUI + database logic)
├── seed_data.py     # Mock-data generator (Thai sample records)
├── warehouse.db     # SQLite database (auto-generated)
└── README.md
```

---

## 🛠️ Tech Stack

**Python** · **Tkinter** · **ttkbootstrap** · **SQLite**

---

## 📄 License

MIT — free to use for learning and portfolio purposes.
