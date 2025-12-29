"""
数据库模型定义
五矿ERP Agent 模拟数据模型
"""
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from .db import Base


class Material(Base):
    """物料主数据"""
    __tablename__ = "materials"

    material_id = Column(String(20), primary_key=True, comment="物料编码")
    name = Column(String(100), nullable=False, comment="物料名称")
    category = Column(String(50), comment="物料类别")
    unit = Column(String(10), default="吨", comment="计量单位")
    specification = Column(String(100), comment="规格型号")
    safety_stock = Column(Float, default=0, comment="安全库存量")
    unit_price = Column(Float, default=0, comment="参考单价")
    description = Column(Text, comment="物料描述")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # 关联
    inventory_records = relationship("Inventory", back_populates="material")
    purchase_orders = relationship("PurchaseOrder", back_populates="material")

    def __repr__(self):
        return f"<Material {self.material_id}: {self.name}>"


class Supplier(Base):
    """供应商主数据"""
    __tablename__ = "suppliers"

    supplier_id = Column(String(20), primary_key=True, comment="供应商编码")
    name = Column(String(100), nullable=False, comment="供应商名称")
    short_name = Column(String(50), comment="简称")
    rating = Column(String(1), default="B", comment="评级(A/B/C/D)")
    contact_person = Column(String(50), comment="联系人")
    contact_phone = Column(String(20), comment="联系电话")
    email = Column(String(100), comment="邮箱")
    address = Column(String(200), comment="地址")
    region = Column(String(50), comment="所属区域")
    business_scope = Column(Text, comment="经营范围")
    cooperation_status = Column(String(20), default="正常", comment="合作状态")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # 关联
    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")

    def __repr__(self):
        return f"<Supplier {self.supplier_id}: {self.name}>"


class PurchaseOrder(Base):
    """采购订单"""
    __tablename__ = "purchase_orders"

    po_id = Column(String(20), primary_key=True, comment="采购订单号")
    supplier_id = Column(String(20), ForeignKey("suppliers.supplier_id"), comment="供应商编码")
    material_id = Column(String(20), ForeignKey("materials.material_id"), comment="物料编码")
    quantity = Column(Float, nullable=False, comment="采购数量")
    unit_price = Column(Float, comment="采购单价")
    total_amount = Column(Float, comment="总金额")
    status = Column(String(20), default="待审批", comment="订单状态")
    order_date = Column(DateTime, default=datetime.now, comment="下单日期")
    expected_date = Column(DateTime, comment="预计到货日期")
    actual_date = Column(DateTime, comment="实际到货日期")
    warehouse = Column(String(50), comment="目标仓库")
    remark = Column(Text, comment="备注")
    created_by = Column(String(50), comment="创建人")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # 关联
    supplier = relationship("Supplier", back_populates="purchase_orders")
    material = relationship("Material", back_populates="purchase_orders")

    def __repr__(self):
        return f"<PurchaseOrder {self.po_id}>"


class Inventory(Base):
    """库存记录"""
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    material_id = Column(String(20), ForeignKey("materials.material_id"), comment="物料编码")
    warehouse = Column(String(50), nullable=False, comment="仓库名称")
    warehouse_code = Column(String(20), comment="仓库编码")
    quantity = Column(Float, default=0, comment="库存数量")
    reserved_quantity = Column(Float, default=0, comment="预留数量")
    available_quantity = Column(Float, default=0, comment="可用数量")
    last_in_date = Column(DateTime, comment="最近入库日期")
    last_out_date = Column(DateTime, comment="最近出库日期")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # 关联
    material = relationship("Material", back_populates="inventory_records")

    def __repr__(self):
        return f"<Inventory {self.material_id}@{self.warehouse}: {self.quantity}>"


class Approval(Base):
    """审批记录"""
    __tablename__ = "approvals"

    approval_id = Column(String(20), primary_key=True, comment="审批单号")
    document_type = Column(String(20), nullable=False, comment="单据类型")
    document_id = Column(String(20), nullable=False, comment="单据编号")
    title = Column(String(200), comment="审批标题")
    amount = Column(Float, comment="涉及金额")
    status = Column(String(20), default="待审批", comment="审批状态")
    current_approver = Column(String(50), comment="当前审批人")
    submit_by = Column(String(50), comment="提交人")
    submit_at = Column(DateTime, default=datetime.now, comment="提交时间")
    approved_at = Column(DateTime, comment="审批时间")
    remark = Column(Text, comment="审批意见")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def __repr__(self):
        return f"<Approval {self.approval_id}: {self.status}>"


class ChatHistory(Base):
    """对话历史"""
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(50), nullable=False, index=True, comment="会话ID")
    role = Column(String(20), nullable=False, comment="角色(user/assistant)")
    content = Column(Text, nullable=False, comment="消息内容")
    tools_used = Column(Text, comment="使用的工具(JSON)")
    data = Column(Text, comment="返回的数据(JSON)")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")

    def __repr__(self):
        return f"<ChatHistory {self.session_id}: {self.role}>"
