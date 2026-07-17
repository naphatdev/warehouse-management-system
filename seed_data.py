"""
seed_data.py
สคริปต์จำลองข้อมูลจำนวนมากสำหรับ Warehouse Management System (warehouse.db)
- สร้างข้อมูลภาษาไทยสมจริง และรักษาความสัมพันธ์ Foreign Key ให้ถูกต้อง
- รันซ้ำได้: ใช้ --reset เพื่อล้างข้อมูลเดิมก่อน (ยกเว้นโครงสร้างตาราง)

วิธีใช้:
    python seed_data.py            # เพิ่มข้อมูลจำลองต่อจากของเดิม
    python seed_data.py --reset    # ล้างข้อมูลทุกตารางแล้วสร้างใหม่
"""

import sqlite3
import random
import sys
from datetime import datetime, timedelta

DB = "warehouse.db"

# ==========================
# ปริมาณข้อมูลที่จะสร้าง (ปรับได้ตามต้องการ)
# ==========================
N_SUPPLIER = 30
N_CUSTOMER = 60
N_EMPLOYEE = 25
N_PRODUCT = 80
N_LOCATION = 40
N_INBOUND = 200
N_OUTBOUND = 300
MAX_DETAIL_LINES = 6  # จำนวนรายการสินค้าสูงสุดต่อ 1 ใบรับ/จ่าย

random.seed(2026)  # ให้ผลลัพธ์คงที่ (ลบออกได้ถ้าต้องการสุ่มใหม่ทุกครั้ง)

# ==========================
# คลังคำภาษาไทยสำหรับสุ่ม
# ==========================
FIRST_NAMES = [
    "สมชาย", "สมหญิง", "วิชัย", "ประเสริฐ", "อรทัย", "กิตติ", "สุนิสา", "ธนวัฒน์",
    "พิมพ์ชนก", "ณัฐพล", "ศิริพร", "อนุชา", "จันทร์เพ็ญ", "ปกรณ์", "เมธาวี",
    "ชลธิชา", "ภาณุพงศ์", "รัชนก", "ธีรภัทร", "กมลชนก", "วรเดช", "สุทธิดา",
    "อภิสิทธิ์", "ปิยะ", "นภัสสร", "ก้องภพ", "ไอริน", "ชนาธิป", "พัชรินทร์", "ธนภัทร",
]
LAST_NAMES = [
    "ใจดี", "รักเรียน", "แสงทอง", "ศรีสุข", "มั่นคง", "วงศ์ไทย", "บุญมี", "ทองคำ",
    "พูนสุข", "เจริญพร", "สายชล", "อินทรีย์", "ประดิษฐ์", "รุ่งเรือง", "กิจเจริญ",
    "พงษ์ไพบูลย์", "สุขสวัสดิ์", "ชัยมงคล", "ธนโชติ", "วัฒนกุล", "เกียรติศักดิ์",
    "อำนวยสุข", "ภักดี", "ไชยวงศ์", "ตันเจริญ",
]
POSITIONS = [
    "พนักงานคลังสินค้า", "หัวหน้าคลัง", "เจ้าหน้าที่รับสินค้า", "เจ้าหน้าที่จ่ายสินค้า",
    "ผู้จัดการคลัง", "พนักงานขับรถโฟล์คลิฟท์", "เจ้าหน้าที่ตรวจนับสต็อก",
    "เจ้าหน้าที่ธุรการคลัง", "หัวหน้าแผนกจัดส่ง", "พนักงานแพ็คสินค้า",
]
COMPANY_PREFIX = ["บริษัท", "ห้างหุ้นส่วนจำกัด", "บจก.", "หจก."]
COMPANY_CORE = [
    "ไทยพัฒนา", "รุ่งเรืองการค้า", "เอเชียซัพพลาย", "สยามอุตสาหกรรม", "โกลบอลเทรด",
    "เจริญโลจิสติกส์", "ยูนิเวอร์แซล", "มหานครขนส่ง", "อีสเทิร์นพาณิชย์", "นครหลวงกรุ๊ป",
    "พรีเมียร์กู๊ดส์", "สมาร์ทเทค", "บูรพาการค้า", "แลนด์มาร์ค", "เมทาลเวิร์ค",
    "ฟู้ดเน็ตเวิร์ค", "ไฮเทคซัพพลาย", "ซันไรส์เทรดดิ้ง", "ทรัพย์ทวีคูณ", "ภูมิใจไทย",
    "ก้าวหน้าวัสดุ", "เพาเวอร์พลัส", "เอ็มเพอเรอร์", "แกรนด์วิว", "ไพศาลพาณิชย์",
]
COMPANY_SUFFIX = ["จำกัด", "จำกัด (มหาชน)", "กรุ๊ป", "อินเตอร์เนชั่นแนล", "(ประเทศไทย)"]

PROVINCES = [
    "กรุงเทพมหานคร", "นนทบุรี", "ปทุมธานี", "สมุทรปราการ", "ชลบุรี", "ระยอง",
    "อยุธยา", "เชียงใหม่", "ขอนแก่น", "นครราชสีมา", "สงขลา", "ภูเก็ต",
    "สุราษฎร์ธานี", "อุดรธานี", "นครปฐม", "ฉะเชิงเทรา",
]
DISTRICTS = [
    "บางรัก", "ห้วยขวาง", "จตุจักร", "บางนา", "ลาดกระบัง", "มีนบุรี", "คลองหลวง",
    "เมือง", "ศรีราชา", "บางพลี", "พระประแดง", "ปากเกร็ด", "ธัญบุรี", "บางบัวทอง",
]
STREETS = ["ถนนสุขุมวิท", "ถนนพระราม 9", "ถนนรัชดาภิเษก", "ถนนเพชรบุรี", "ถนนบางนา-ตราด",
           "ถนนพหลโยธิน", "ถนนวิภาวดี", "ถนนลาดพร้าว", "ถนนเทพารักษ์", "ถนนบางกรวย"]

# หมวดหมู่สินค้า -> รายชื่อสินค้า, หน่วย
PRODUCT_CATALOG = {
    "เครื่องดื่ม": (["น้ำดื่ม 600ml", "น้ำอัดลม 325ml", "กาแฟกระป๋อง", "ชาเขียวขวด",
                    "นมกล่อง UHT", "น้ำผลไม้ 1L", "เครื่องดื่มชูกำลัง", "โซดา 325ml"], "แพ็ค"),
    "อาหารแห้ง": (["ข้าวสาร 5kg", "บะหมี่กึ่งสำเร็จรูป", "ปลากระป๋อง", "น้ำปลา 700ml",
                   "น้ำมันพืช 1L", "น้ำตาลทราย 1kg", "ซอสหอยนางรม", "แป้งสาลี 1kg"], "ลัง"),
    "ของใช้ในบ้าน": (["ผงซักฟอก 2kg", "น้ำยาล้างจาน", "กระดาษทิชชู่", "น้ำยาปรับผ้านุ่ม",
                      "สบู่ก้อน", "แชมพู 400ml", "ยาสีฟัน", "น้ำยาถูพื้น"], "แพ็ค"),
    "อิเล็กทรอนิกส์": (["หลอดไฟ LED", "ปลั๊กพ่วง", "แบตเตอรี่ AA", "สายชาร์จ USB",
                        "พัดลมตั้งโต๊ะ", "หูฟัง", "เมาส์ไร้สาย", "คีย์บอร์ด"], "ชิ้น"),
    "วัสดุก่อสร้าง": (["ปูนซีเมนต์ 50kg", "อิฐมอญ", "เหล็กเส้น", "สีทาบ้าน 5L",
                       "กระเบื้อง", "ท่อ PVC", "ตะปู 1kg", "ไม้อัด"], "ถุง"),
    "เครื่องเขียน": (["ปากกาลูกลื่น", "สมุดโน้ต", "กระดาษ A4", "แฟ้มเอกสาร",
                     "ดินสอ 2B", "เทปกาว", "ลวดเย็บกระดาษ", "ไฮไลท์"], "กล่อง"),
    "เสื้อผ้า": (["เสื้อยืดคอกลม", "กางเกงยีนส์", "ถุงเท้า", "หมวกแก๊ป",
                 "เสื้อโปโล", "ผ้าขนหนู", "ชุดทำงาน", "รองเท้าผ้าใบ"], "โหล"),
    "เครื่องมือช่าง": (["ไขควงชุด", "ค้อน", "ประแจเลื่อน", "เลื่อยมือ",
                       "สว่านไฟฟ้า", "คีมล็อค", "ตลับเมตร", "กล่องเครื่องมือ"], "ชุด"),
}

STATUS_INBOUND = ["รอตรวจรับ", "กำลังตรวจนับ", "รับเข้าคลังแล้ว", "ยกเลิก"]
STATUS_OUTBOUND = ["รอจัดสินค้า", "กำลังแพ็ค", "จัดส่งแล้ว", "ยกเลิก"]

ZONES = ["A", "B", "C", "D", "E"]


# ==========================
# ฟังก์ชันช่วยสุ่ม
# ==========================
def rand_phone():
    return "0" + random.choice("689") + "".join(random.choice("0123456789") for _ in range(8))


def rand_address():
    return f"{random.randint(1, 999)}/{random.randint(1, 99)} {random.choice(STREETS)} " \
           f"เขต/อ.{random.choice(DISTRICTS)} จ.{random.choice(PROVINCES)} {random.randint(10000, 99999)}"


def company_name():
    core = random.choice(COMPANY_CORE)
    return f"{random.choice(COMPANY_PREFIX)} {core} {random.choice(COMPANY_SUFFIX)}"


def rand_date(start_days_ago=540, end_days_ago=0):
    day = random.randint(end_days_ago, start_days_ago)
    d = datetime.now() - timedelta(days=day, hours=random.randint(0, 23),
                                   minutes=random.randint(0, 59))
    return d.strftime("%Y-%m-%d %H:%M:%S")


def email_from(name_th, domain_pool=("gmail.com", "hotmail.com", "outlook.com", "company.co.th")):
    # แปลงเป็น slug แบบสุ่ม (ไม่ต้องถอดเสียงจริง เอาแค่ให้ดูเป็นอีเมล)
    slug = "user" + str(random.randint(1000, 9999))
    return f"{slug}@{random.choice(domain_pool)}"


# ==========================
# MAIN SEED
# ==========================
def reset_data(c):
    tables = ["OutboundDetail", "InboundDetail", "Outbound", "Inbound",
              "Product", "Location", "Employee", "Customer", "Supplier", "ActivityLog"]
    for t in tables:
        c.execute(f"DELETE FROM {t}")
    c.execute("DELETE FROM sqlite_sequence")
    print(">> ล้างข้อมูลเดิมทั้งหมดแล้ว")


def seed():
    reset = "--reset" in sys.argv
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    if reset:
        reset_data(c)

    # ---- Supplier ----
    supplier_ids = []
    for _ in range(N_SUPPLIER):
        name = company_name()
        contact = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        c.execute(
            "INSERT INTO Supplier (SupplierName, Address, Phone, Email, ContactPerson) VALUES (?,?,?,?,?)",
            (name, rand_address(), rand_phone(), email_from(name), contact),
        )
        supplier_ids.append(c.lastrowid)

    # ---- Customer ----
    customer_ids = []
    for _ in range(N_CUSTOMER):
        # ลูกค้ามีทั้งบริษัทและบุคคล
        if random.random() < 0.6:
            name = company_name()
        else:
            name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        c.execute(
            "INSERT INTO Customer (CustomerName, Address, Phone, Email) VALUES (?,?,?,?)",
            (name, rand_address(), rand_phone(), email_from(name)),
        )
        customer_ids.append(c.lastrowid)

    # ---- Employee ----
    employee_ids = []
    for _ in range(N_EMPLOYEE):
        fn = random.choice(FIRST_NAMES)
        ln = random.choice(LAST_NAMES)
        c.execute(
            "INSERT INTO Employee (FirstName, LastName, Position, Phone, Email) VALUES (?,?,?,?,?)",
            (fn, ln, random.choice(POSITIONS), rand_phone(), email_from(fn)),
        )
        employee_ids.append(c.lastrowid)

    # ---- Product ----
    product_ids = []
    product_price = {}  # ProductID -> ราคาขายมาตรฐาน
    flat_products = []
    for cat, (items, unit) in PRODUCT_CATALOG.items():
        for it in items:
            flat_products.append((it, cat, unit))
    random.shuffle(flat_products)
    # ทำให้ครบ N_PRODUCT (สุ่มเลือกซ้ำได้พร้อมเติมเลขรุ่น)
    idx = 0
    while len(product_ids) < N_PRODUCT:
        base = flat_products[idx % len(flat_products)]
        suffix = "" if idx < len(flat_products) else f" รุ่น {random.choice('XYZ')}{random.randint(1,99)}"
        name = base[0] + suffix
        cat = base[1]
        unit = base[2]
        weight = round(random.uniform(0.2, 25.0), 2)
        price = round(random.uniform(15, 3500), 2)
        c.execute(
            "INSERT INTO Product (ProductName, Category, Unit, Weight, Price) VALUES (?,?,?,?,?)",
            (name, cat, unit, weight, price),
        )
        pid = c.lastrowid
        product_ids.append(pid)
        product_price[pid] = price
        idx += 1

    # ---- Location ----
    location_ids = []
    for i in range(N_LOCATION):
        zone = ZONES[i % len(ZONES)]
        rack = (i // len(ZONES)) + 1
        name = f"โซน {zone} - ชั้นวาง {rack:02d}"
        capacity = random.choice([500, 800, 1000, 1500, 2000, 3000])
        c.execute("INSERT INTO Location (LocationName, Capacity) VALUES (?,?)", (name, capacity))
        location_ids.append(c.lastrowid)

    # ---- Inbound + InboundDetail ----
    inbound_count = 0
    inbound_detail_count = 0
    for _ in range(N_INBOUND):
        c.execute(
            "INSERT INTO Inbound (InboundDate, InboundBy, Status, SupplierID) VALUES (?,?,?,?)",
            (rand_date(), random.choice(employee_ids),
             random.choices(STATUS_INBOUND, weights=[10, 15, 70, 5])[0],
             random.choice(supplier_ids)),
        )
        inbound_id = c.lastrowid
        inbound_count += 1
        lines = random.randint(1, MAX_DETAIL_LINES)
        chosen = random.sample(product_ids, min(lines, len(product_ids)))
        for pid in chosen:
            # ราคารับเข้าถูกกว่าราคาขายเล็กน้อย
            unit_price = round(product_price[pid] * random.uniform(0.55, 0.85), 2)
            qty = random.randint(10, 500)
            c.execute(
                "INSERT INTO InboundDetail (InboundID, ProductID, UnitPrice, Quantity) VALUES (?,?,?,?)",
                (inbound_id, pid, unit_price, qty),
            )
            inbound_detail_count += 1

    # ---- Outbound + OutboundDetail ----
    outbound_count = 0
    outbound_detail_count = 0
    for _ in range(N_OUTBOUND):
        c.execute(
            "INSERT INTO Outbound (OutboundDate, OutboundBy, Status, CustomerID) VALUES (?,?,?,?)",
            (rand_date(), random.choice(employee_ids),
             random.choices(STATUS_OUTBOUND, weights=[10, 15, 70, 5])[0],
             random.choice(customer_ids)),
        )
        outbound_id = c.lastrowid
        outbound_count += 1
        lines = random.randint(1, MAX_DETAIL_LINES)
        chosen = random.sample(product_ids, min(lines, len(product_ids)))
        for pid in chosen:
            # ราคาขายตามราคามาตรฐาน +/- เล็กน้อย
            unit_price = round(product_price[pid] * random.uniform(0.95, 1.15), 2)
            qty = random.randint(1, 200)
            c.execute(
                "INSERT INTO OutboundDetail (OutboundID, ProductID, UnitPrice, Quantity) VALUES (?,?,?,?)",
                (outbound_id, pid, unit_price, qty),
            )
            outbound_detail_count += 1

    # ---- ActivityLog (จำลอง log ย้อนหลัง) ----
    log_count = 0
    actions = ["ADD", "UPDATE", "DELETE"]
    log_tables = ["Supplier", "Customer", "Product", "Inbound", "Outbound", "Employee"]
    for _ in range(150):
        t = random.choice(log_tables)
        act = random.choices(actions, weights=[60, 30, 10])[0]
        rec = random.randint(1, 100)
        ts = rand_date()
        c.execute(
            "INSERT INTO ActivityLog (TableName, Action, RecordID, Description, Timestamp) VALUES (?,?,?,?,?)",
            (t, act, rec, f"{act} record on {t} (จำลองข้อมูล)", ts),
        )
        log_count += 1

    conn.commit()

    # ---- สรุปผล ----
    print("=" * 45)
    print(" สร้างข้อมูลจำลองเสร็จสิ้น")
    print("=" * 45)
    for tbl in ["Supplier", "Customer", "Employee", "Product", "Location",
                "Inbound", "InboundDetail", "Outbound", "OutboundDetail", "ActivityLog"]:
        n = c.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        print(f"  {tbl:<16}: {n:>6} แถว")
    print("=" * 45)
    conn.close()


if __name__ == "__main__":
    seed()
