"""
初始化示例数据
五矿集团ERP模拟数据
"""
from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from .db import engine, SessionLocal, Base
from .models import Material, Supplier, PurchaseOrder, Inventory, Approval


def init_database():
    """初始化数据库表"""
    Base.metadata.create_all(bind=engine)


def init_materials(db: Session):
    """初始化物料数据"""
    materials = [
        Material(
            material_id="MAT001",
            name="铜矿石",
            category="矿产原料",
            unit="吨",
            specification="含铜量≥20%",
            safety_stock=5000,
            unit_price=4500,
            description="高品位铜矿石，主要用于冶炼电解铜"
        ),
        Material(
            material_id="MAT002",
            name="铁矿石",
            category="矿产原料",
            unit="吨",
            specification="含铁量≥60%",
            safety_stock=10000,
            unit_price=800,
            description="高品位铁矿石，用于钢铁冶炼"
        ),
        Material(
            material_id="MAT003",
            name="锌矿石",
            category="矿产原料",
            unit="吨",
            specification="含锌量≥15%",
            safety_stock=3000,
            unit_price=3200,
            description="锌矿石原料，用于锌锭生产"
        ),
        Material(
            material_id="MAT004",
            name="铅矿石",
            category="矿产原料",
            unit="吨",
            specification="含铅量≥10%",
            safety_stock=2000,
            unit_price=2800,
            description="铅矿石原料"
        ),
        Material(
            material_id="MAT005",
            name="电解铜",
            category="金属成品",
            unit="吨",
            specification="Cu≥99.95%",
            safety_stock=1000,
            unit_price=68000,
            description="高纯度电解铜，符合国标GB/T 467"
        ),
        Material(
            material_id="MAT006",
            name="锌锭",
            category="金属成品",
            unit="吨",
            specification="Zn≥99.995%",
            safety_stock=800,
            unit_price=22000,
            description="高纯度锌锭"
        ),
        Material(
            material_id="MAT007",
            name="钢材",
            category="金属成品",
            unit="吨",
            specification="HRB400",
            safety_stock=5000,
            unit_price=4200,
            description="螺纹钢，建筑用钢材"
        ),
        Material(
            material_id="MAT008",
            name="硫酸",
            category="化工原料",
            unit="吨",
            specification="浓度98%",
            safety_stock=500,
            unit_price=600,
            description="工业级硫酸，用于湿法冶金"
        ),
    ]

    for material in materials:
        existing = db.query(Material).filter(Material.material_id == material.material_id).first()
        if not existing:
            db.add(material)

    db.commit()


def init_suppliers(db: Session):
    """初始化供应商数据"""
    suppliers = [
        Supplier(
            supplier_id="SUP001",
            name="云南铜业股份有限公司",
            short_name="云南铜业",
            rating="A",
            contact_person="张经理",
            contact_phone="0871-68888888",
            email="contact@yncu.com",
            address="云南省昆明市西山区",
            region="西南",
            business_scope="铜矿开采、铜冶炼、铜加工",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP002",
            name="江西铜业集团有限公司",
            short_name="江铜集团",
            rating="A",
            contact_person="李总监",
            contact_phone="0791-88888888",
            email="contact@jxcu.com",
            address="江西省南昌市高新区",
            region="华东",
            business_scope="铜矿开采、铜冶炼、铜深加工",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP003",
            name="河北钢铁集团有限公司",
            short_name="河钢集团",
            rating="A",
            contact_person="王经理",
            contact_phone="0311-88888888",
            email="contact@hbsteel.com",
            address="河北省石家庄市长安区",
            region="华北",
            business_scope="钢铁生产、矿产开发",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP004",
            name="中国铝业集团有限公司",
            short_name="中铝集团",
            rating="A",
            contact_person="赵总",
            contact_phone="010-88888888",
            email="contact@chalco.com",
            address="北京市海淀区",
            region="华北",
            business_scope="铝土矿开采、氧化铝生产、电解铝生产",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP005",
            name="广西华锡集团股份有限公司",
            short_name="华锡集团",
            rating="B",
            contact_person="陈经理",
            contact_phone="0772-88888888",
            email="contact@gxhuaxi.com",
            address="广西壮族自治区柳州市",
            region="华南",
            business_scope="锡矿开采、锡冶炼、锡深加工",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP006",
            name="甘肃金川集团股份有限公司",
            short_name="金川集团",
            rating="A",
            contact_person="刘总监",
            contact_phone="0935-88888888",
            email="contact@jnmc.com",
            address="甘肃省金昌市",
            region="西北",
            business_scope="镍钴矿开采、冶炼、深加工",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP007",
            name="湖南有色金属控股集团",
            short_name="湖南有色",
            rating="B",
            contact_person="黄经理",
            contact_phone="0731-88888888",
            email="contact@hnyouse.com",
            address="湖南省长沙市",
            region="华中",
            business_scope="有色金属矿产开发、冶炼",
            cooperation_status="正常"
        ),
        Supplier(
            supplier_id="SUP008",
            name="内蒙古远兴能源股份有限公司",
            short_name="远兴能源",
            rating="B",
            contact_person="孙经理",
            contact_phone="0471-88888888",
            email="contact@yxny.com",
            address="内蒙古自治区呼和浩特市",
            region="华北",
            business_scope="煤化工、天然碱开发",
            cooperation_status="正常"
        ),
    ]

    for supplier in suppliers:
        existing = db.query(Supplier).filter(Supplier.supplier_id == supplier.supplier_id).first()
        if not existing:
            db.add(supplier)

    db.commit()


def init_inventory(db: Session):
    """初始化库存数据"""
    warehouses = [
        ("华东仓库", "WH-HD"),
        ("华北仓库", "WH-HB"),
        ("西南仓库", "WH-XN"),
        ("华南仓库", "WH-HN"),
    ]

    materials = db.query(Material).all()

    for material in materials:
        for wh_name, wh_code in warehouses:
            # 随机生成库存量
            base_qty = material.safety_stock * random.uniform(0.3, 1.5)
            quantity = round(base_qty, 2)

            existing = db.query(Inventory).filter(
                Inventory.material_id == material.material_id,
                Inventory.warehouse == wh_name
            ).first()

            if not existing:
                inventory = Inventory(
                    material_id=material.material_id,
                    warehouse=wh_name,
                    warehouse_code=wh_code,
                    quantity=quantity,
                    reserved_quantity=round(quantity * 0.1, 2),
                    available_quantity=round(quantity * 0.9, 2),
                    last_in_date=datetime.now() - timedelta(days=random.randint(1, 30)),
                    last_out_date=datetime.now() - timedelta(days=random.randint(1, 15))
                )
                db.add(inventory)

    db.commit()


def init_purchase_orders(db: Session):
    """初始化采购订单数据"""
    statuses = ["待审批", "已审批", "已发货", "已完成", "已取消"]
    creators = ["张三", "李四", "王五", "赵六"]
    warehouses = ["华东仓库", "华北仓库", "西南仓库", "华南仓库"]

    materials = db.query(Material).all()
    suppliers = db.query(Supplier).all()

    for i in range(1, 21):
        po_id = f"PO2024{str(i).zfill(4)}"
        existing = db.query(PurchaseOrder).filter(PurchaseOrder.po_id == po_id).first()

        if not existing:
            material = random.choice(materials)
            supplier = random.choice(suppliers)
            quantity = random.randint(100, 2000)
            unit_price = material.unit_price * random.uniform(0.95, 1.05)

            order = PurchaseOrder(
                po_id=po_id,
                supplier_id=supplier.supplier_id,
                material_id=material.material_id,
                quantity=quantity,
                unit_price=round(unit_price, 2),
                total_amount=round(quantity * unit_price, 2),
                status=random.choice(statuses),
                order_date=datetime.now() - timedelta(days=random.randint(1, 90)),
                expected_date=datetime.now() + timedelta(days=random.randint(7, 30)),
                warehouse=random.choice(warehouses),
                created_by=random.choice(creators),
                remark=f"常规采购订单-{material.name}"
            )
            db.add(order)

    db.commit()


def init_approvals(db: Session):
    """初始化审批数据"""
    orders = db.query(PurchaseOrder).filter(PurchaseOrder.status == "待审批").all()
    approvers = ["财务总监", "采购经理", "副总经理", "总经理"]

    for i, order in enumerate(orders):
        approval_id = f"APR2024{str(i + 1).zfill(4)}"
        existing = db.query(Approval).filter(Approval.approval_id == approval_id).first()

        if not existing:
            approval = Approval(
                approval_id=approval_id,
                document_type="采购订单",
                document_id=order.po_id,
                title=f"采购申请-{order.material.name if order.material else '物料'}-{order.quantity}吨",
                amount=order.total_amount,
                status="待审批",
                current_approver=random.choice(approvers),
                submit_by=order.created_by,
                submit_at=order.order_date
            )
            db.add(approval)

    db.commit()


def init_all_data():
    """初始化所有示例数据"""
    print("正在初始化数据库...")
    init_database()

    db = SessionLocal()
    try:
        print("初始化物料数据...")
        init_materials(db)

        print("初始化供应商数据...")
        init_suppliers(db)

        print("初始化库存数据...")
        init_inventory(db)

        print("初始化采购订单数据...")
        init_purchase_orders(db)

        print("初始化审批数据...")
        init_approvals(db)

        print("数据初始化完成!")
    finally:
        db.close()


if __name__ == "__main__":
    init_all_data()
