"""
订单工具
提供采购订单查询、创建等功能
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
import uuid

from .base import BaseTool
from app.database.models import PurchaseOrder, Material, Supplier, Approval


class OrderTool(BaseTool):
    """订单工具"""

    def get_functions_schema(self) -> List[Dict]:
        """获取函数定义"""
        return [
            {
                "name": "query_orders",
                "description": "查询采购订单，可按状态、供应商、物料、日期等条件筛选",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["待审批", "已审批", "已发货", "已完成", "已取消"],
                            "description": "订单状态"
                        },
                        "supplier_name": {
                            "type": "string",
                            "description": "供应商名称（模糊匹配）"
                        },
                        "material_name": {
                            "type": "string",
                            "description": "物料名称（模糊匹配）"
                        },
                        "days": {
                            "type": "integer",
                            "description": "查询最近N天的订单，默认30天"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "返回记录数限制，默认20"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_order_detail",
                "description": "获取采购订单详情",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "po_id": {
                            "type": "string",
                            "description": "采购订单号"
                        }
                    },
                    "required": ["po_id"]
                }
            },
            {
                "name": "create_order",
                "description": "创建采购订单（草稿状态）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "material_name": {
                            "type": "string",
                            "description": "物料名称"
                        },
                        "material_id": {
                            "type": "string",
                            "description": "物料编码"
                        },
                        "supplier_name": {
                            "type": "string",
                            "description": "供应商名称"
                        },
                        "supplier_id": {
                            "type": "string",
                            "description": "供应商编码"
                        },
                        "quantity": {
                            "type": "number",
                            "description": "采购数量"
                        },
                        "warehouse": {
                            "type": "string",
                            "description": "目标仓库"
                        },
                        "remark": {
                            "type": "string",
                            "description": "备注"
                        }
                    },
                    "required": ["quantity"]
                }
            },
            {
                "name": "get_order_statistics",
                "description": "获取订单统计信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "period": {
                            "type": "string",
                            "enum": ["week", "month", "quarter", "year"],
                            "description": "统计周期：week(本周)、month(本月)、quarter(本季度)、year(本年)"
                        }
                    },
                    "required": []
                }
            }
        ]

    def query_orders(
        self,
        status: Optional[str] = None,
        supplier_name: Optional[str] = None,
        material_name: Optional[str] = None,
        days: int = 30,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        查询采购订单

        Args:
            status: 订单状态
            supplier_name: 供应商名称
            material_name: 物料名称
            days: 最近N天
            limit: 返回记录数限制

        Returns:
            订单查询结果
        """
        try:
            query = self.db.query(PurchaseOrder).join(
                Material, PurchaseOrder.material_id == Material.material_id, isouter=True
            ).join(
                Supplier, PurchaseOrder.supplier_id == Supplier.supplier_id, isouter=True
            )

            # 日期过滤
            start_date = datetime.now() - timedelta(days=days)
            query = query.filter(PurchaseOrder.order_date >= start_date)

            # 状态过滤
            if status:
                query = query.filter(PurchaseOrder.status == status)

            # 供应商过滤
            if supplier_name:
                query = query.filter(Supplier.name.like(f"%{supplier_name}%"))

            # 物料过滤
            if material_name:
                query = query.filter(Material.name.like(f"%{material_name}%"))

            # 排序和限制
            query = query.order_by(PurchaseOrder.order_date.desc()).limit(limit)

            results = query.all()

            orders = []
            total_amount = 0

            for order in results:
                orders.append({
                    "po_id": order.po_id,
                    "material_id": order.material_id,
                    "material_name": order.material.name if order.material else "未知",
                    "supplier_id": order.supplier_id,
                    "supplier_name": order.supplier.name if order.supplier else "未知",
                    "quantity": order.quantity,
                    "unit_price": order.unit_price,
                    "total_amount": order.total_amount,
                    "status": order.status,
                    "order_date": order.order_date.strftime("%Y-%m-%d") if order.order_date else None,
                    "warehouse": order.warehouse,
                    "created_by": order.created_by
                })
                total_amount += order.total_amount or 0

            return self._format_result({
                "orders": orders,
                "total_records": len(orders),
                "total_amount": round(total_amount, 2)
            })

        except Exception as e:
            return self._format_error(f"查询订单失败: {str(e)}")

    def get_order_detail(self, po_id: str) -> Dict[str, Any]:
        """
        获取订单详情

        Args:
            po_id: 采购订单号

        Returns:
            订单详情
        """
        try:
            order = self.db.query(PurchaseOrder).filter(
                PurchaseOrder.po_id == po_id
            ).first()

            if not order:
                return self._format_error(f"未找到订单: {po_id}")

            detail = {
                "po_id": order.po_id,
                "material": {
                    "id": order.material_id,
                    "name": order.material.name if order.material else "未知",
                    "category": order.material.category if order.material else "未知",
                    "unit": order.material.unit if order.material else "吨"
                },
                "supplier": {
                    "id": order.supplier_id,
                    "name": order.supplier.name if order.supplier else "未知",
                    "rating": order.supplier.rating if order.supplier else "未知",
                    "contact": order.supplier.contact_person if order.supplier else "未知"
                },
                "quantity": order.quantity,
                "unit_price": order.unit_price,
                "total_amount": order.total_amount,
                "status": order.status,
                "order_date": order.order_date.strftime("%Y-%m-%d %H:%M") if order.order_date else None,
                "expected_date": order.expected_date.strftime("%Y-%m-%d") if order.expected_date else None,
                "actual_date": order.actual_date.strftime("%Y-%m-%d") if order.actual_date else None,
                "warehouse": order.warehouse,
                "created_by": order.created_by,
                "remark": order.remark
            }

            return self._format_result(detail)

        except Exception as e:
            return self._format_error(f"获取订单详情失败: {str(e)}")

    def create_order(
        self,
        quantity: float,
        material_name: Optional[str] = None,
        material_id: Optional[str] = None,
        supplier_name: Optional[str] = None,
        supplier_id: Optional[str] = None,
        warehouse: Optional[str] = None,
        remark: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        创建采购订单

        Args:
            quantity: 采购数量
            material_name: 物料名称
            material_id: 物料编码
            supplier_name: 供应商名称
            supplier_id: 供应商编码
            warehouse: 目标仓库
            remark: 备注

        Returns:
            创建结果
        """
        try:
            # 查找物料
            material = None
            if material_id:
                material = self.db.query(Material).filter(
                    Material.material_id == material_id
                ).first()
            elif material_name:
                material = self.db.query(Material).filter(
                    Material.name.like(f"%{material_name}%")
                ).first()

            if not material:
                return self._format_error("未找到指定物料，请检查物料名称或编码")

            # 查找供应商
            supplier = None
            if supplier_id:
                supplier = self.db.query(Supplier).filter(
                    Supplier.supplier_id == supplier_id
                ).first()
            elif supplier_name:
                supplier = self.db.query(Supplier).filter(
                    Supplier.name.like(f"%{supplier_name}%")
                ).first()

            if not supplier:
                # 如果未指定供应商，选择评级最高的
                supplier = self.db.query(Supplier).order_by(Supplier.rating).first()

            # 生成订单号
            po_id = f"PO{datetime.now().strftime('%Y%m%d%H%M%S')}"

            # 计算金额
            unit_price = material.unit_price
            total_amount = quantity * unit_price

            # 创建订单
            order = PurchaseOrder(
                po_id=po_id,
                material_id=material.material_id,
                supplier_id=supplier.supplier_id if supplier else None,
                quantity=quantity,
                unit_price=unit_price,
                total_amount=total_amount,
                status="待审批",
                order_date=datetime.now(),
                expected_date=datetime.now() + timedelta(days=14),
                warehouse=warehouse or "华东仓库",
                created_by="系统用户",
                remark=remark or f"Agent创建-{material.name}采购"
            )

            self.db.add(order)

            # 创建审批单
            approval = Approval(
                approval_id=f"APR{datetime.now().strftime('%Y%m%d%H%M%S')}",
                document_type="采购订单",
                document_id=po_id,
                title=f"采购申请-{material.name}-{quantity}{material.unit}",
                amount=total_amount,
                status="待审批",
                current_approver="采购经理" if total_amount <= 500000 else "财务总监",
                submit_by="系统用户",
                submit_at=datetime.now()
            )

            self.db.add(approval)
            self.db.commit()

            return self._format_result({
                "po_id": po_id,
                "material": {
                    "id": material.material_id,
                    "name": material.name
                },
                "supplier": {
                    "id": supplier.supplier_id if supplier else None,
                    "name": supplier.name if supplier else "待分配"
                },
                "quantity": quantity,
                "unit": material.unit,
                "unit_price": unit_price,
                "total_amount": total_amount,
                "status": "待审批",
                "warehouse": warehouse or "华东仓库",
                "expected_date": (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
            }, "采购订单创建成功，已提交审批")

        except Exception as e:
            self.db.rollback()
            return self._format_error(f"创建订单失败: {str(e)}")

    def get_order_statistics(self, period: str = "month") -> Dict[str, Any]:
        """
        获取订单统计

        Args:
            period: 统计周期

        Returns:
            统计结果
        """
        try:
            # 确定日期范围
            now = datetime.now()
            if period == "week":
                start_date = now - timedelta(days=7)
            elif period == "month":
                start_date = now.replace(day=1)
            elif period == "quarter":
                quarter_month = ((now.month - 1) // 3) * 3 + 1
                start_date = now.replace(month=quarter_month, day=1)
            else:  # year
                start_date = now.replace(month=1, day=1)

            # 查询订单
            orders = self.db.query(PurchaseOrder).filter(
                PurchaseOrder.order_date >= start_date
            ).all()

            # 统计
            status_count = {}
            total_amount = 0
            total_quantity = 0

            for order in orders:
                status = order.status
                status_count[status] = status_count.get(status, 0) + 1
                total_amount += order.total_amount or 0
                total_quantity += order.quantity or 0

            return self._format_result({
                "period": period,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": now.strftime("%Y-%m-%d"),
                "total_orders": len(orders),
                "total_amount": round(total_amount, 2),
                "total_quantity": round(total_quantity, 2),
                "status_distribution": status_count
            })

        except Exception as e:
            return self._format_error(f"获取订单统计失败: {str(e)}")
