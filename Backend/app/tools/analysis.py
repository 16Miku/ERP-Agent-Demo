"""
分析工具
提供数据分析、报表生成等功能
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from .base import BaseTool
from app.database.models import PurchaseOrder, Inventory, Material, Supplier, Approval


class AnalysisTool(BaseTool):
    """分析工具"""

    def get_functions_schema(self) -> List[Dict]:
        """获取函数定义"""
        return [
            {
                "name": "analyze_inventory",
                "description": "分析库存情况，包括库存分布、周转情况、预警分析等",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "analysis_type": {
                            "type": "string",
                            "enum": ["distribution", "warning", "value"],
                            "description": "分析类型：distribution(库存分布)、warning(预警分析)、value(库存价值)"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "analyze_purchase",
                "description": "分析采购情况，包括采购趋势、供应商分析、成本分析等",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "analysis_type": {
                            "type": "string",
                            "enum": ["trend", "supplier", "cost", "category"],
                            "description": "分析类型：trend(采购趋势)、supplier(供应商分析)、cost(成本分析)、category(品类分析)"
                        },
                        "period": {
                            "type": "string",
                            "enum": ["month", "quarter", "year"],
                            "description": "分析周期"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "query_approvals",
                "description": "查询待审批单据",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["待审批", "已审批", "已拒绝"],
                            "description": "审批状态"
                        },
                        "approver": {
                            "type": "string",
                            "description": "审批人"
                        },
                        "document_type": {
                            "type": "string",
                            "description": "单据类型，如：采购订单"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "generate_report",
                "description": "生成业务报表",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "report_type": {
                            "type": "string",
                            "enum": ["purchase_summary", "inventory_status", "supplier_performance"],
                            "description": "报表类型"
                        },
                        "period": {
                            "type": "string",
                            "enum": ["week", "month", "quarter"],
                            "description": "报表周期"
                        }
                    },
                    "required": ["report_type"]
                }
            }
        ]

    def analyze_inventory(self, analysis_type: str = "distribution") -> Dict[str, Any]:
        """
        库存分析

        Args:
            analysis_type: 分析类型

        Returns:
            分析结果
        """
        try:
            if analysis_type == "distribution":
                # 按仓库统计
                warehouse_stats = self.db.query(
                    Inventory.warehouse,
                    func.sum(Inventory.quantity).label("total_quantity"),
                    func.count(Inventory.material_id.distinct()).label("material_count")
                ).group_by(Inventory.warehouse).all()

                # 按类别统计
                category_stats = self.db.query(
                    Material.category,
                    func.sum(Inventory.quantity).label("total_quantity")
                ).join(Inventory).group_by(Material.category).all()

                return self._format_result({
                    "by_warehouse": [
                        {
                            "warehouse": row.warehouse,
                            "total_quantity": round(row.total_quantity, 2),
                            "material_count": row.material_count
                        }
                        for row in warehouse_stats
                    ],
                    "by_category": [
                        {
                            "category": row.category,
                            "total_quantity": round(row.total_quantity, 2)
                        }
                        for row in category_stats
                    ]
                })

            elif analysis_type == "warning":
                # 库存预警分析
                materials = self.db.query(Material).all()
                inventory_totals = {}

                for inv in self.db.query(Inventory).all():
                    if inv.material_id not in inventory_totals:
                        inventory_totals[inv.material_id] = 0
                    inventory_totals[inv.material_id] += inv.quantity

                warnings = []
                normal = []

                for material in materials:
                    current_stock = inventory_totals.get(material.material_id, 0)
                    status = "正常" if current_stock >= material.safety_stock else "预警"
                    item = {
                        "material_id": material.material_id,
                        "material_name": material.name,
                        "current_stock": round(current_stock, 2),
                        "safety_stock": material.safety_stock,
                        "status": status
                    }
                    if status == "预警":
                        item["shortage"] = round(material.safety_stock - current_stock, 2)
                        warnings.append(item)
                    else:
                        normal.append(item)

                return self._format_result({
                    "warning_count": len(warnings),
                    "normal_count": len(normal),
                    "warning_items": warnings,
                    "summary": f"共{len(materials)}种物料，{len(warnings)}种低于安全库存"
                })

            elif analysis_type == "value":
                # 库存价值分析
                value_stats = self.db.query(
                    Material.category,
                    func.sum(Inventory.quantity * Material.unit_price).label("total_value")
                ).join(Inventory).group_by(Material.category).all()

                total_value = sum(row.total_value or 0 for row in value_stats)

                return self._format_result({
                    "total_value": round(total_value, 2),
                    "by_category": [
                        {
                            "category": row.category,
                            "value": round(row.total_value or 0, 2),
                            "percentage": round((row.total_value or 0) / total_value * 100, 1) if total_value > 0 else 0
                        }
                        for row in value_stats
                    ]
                })

            return self._format_error("不支持的分析类型")

        except Exception as e:
            return self._format_error(f"库存分析失败: {str(e)}")

    def analyze_purchase(
        self,
        analysis_type: str = "trend",
        period: str = "month"
    ) -> Dict[str, Any]:
        """
        采购分析

        Args:
            analysis_type: 分析类型
            period: 分析周期

        Returns:
            分析结果
        """
        try:
            # 确定日期范围
            now = datetime.now()
            if period == "month":
                start_date = now.replace(day=1)
            elif period == "quarter":
                quarter_month = ((now.month - 1) // 3) * 3 + 1
                start_date = now.replace(month=quarter_month, day=1)
            else:  # year
                start_date = now.replace(month=1, day=1)

            orders = self.db.query(PurchaseOrder).filter(
                PurchaseOrder.order_date >= start_date
            ).all()

            if analysis_type == "trend":
                # 按日期统计
                daily_stats = {}
                for order in orders:
                    date_key = order.order_date.strftime("%Y-%m-%d")
                    if date_key not in daily_stats:
                        daily_stats[date_key] = {"count": 0, "amount": 0}
                    daily_stats[date_key]["count"] += 1
                    daily_stats[date_key]["amount"] += order.total_amount or 0

                trend_data = [
                    {"date": date, "order_count": stats["count"], "amount": round(stats["amount"], 2)}
                    for date, stats in sorted(daily_stats.items())
                ]

                return self._format_result({
                    "period": period,
                    "total_orders": len(orders),
                    "total_amount": round(sum(o.total_amount or 0 for o in orders), 2),
                    "trend": trend_data
                })

            elif analysis_type == "supplier":
                # 按供应商统计
                supplier_stats = {}
                for order in orders:
                    supplier_name = order.supplier.name if order.supplier else "未知"
                    if supplier_name not in supplier_stats:
                        supplier_stats[supplier_name] = {"count": 0, "amount": 0}
                    supplier_stats[supplier_name]["count"] += 1
                    supplier_stats[supplier_name]["amount"] += order.total_amount or 0

                return self._format_result({
                    "period": period,
                    "by_supplier": [
                        {
                            "supplier": name,
                            "order_count": stats["count"],
                            "amount": round(stats["amount"], 2)
                        }
                        for name, stats in sorted(
                            supplier_stats.items(),
                            key=lambda x: x[1]["amount"],
                            reverse=True
                        )
                    ]
                })

            elif analysis_type == "cost":
                # 成本分析（按物料）
                material_stats = {}
                for order in orders:
                    material_name = order.material.name if order.material else "未知"
                    if material_name not in material_stats:
                        material_stats[material_name] = {
                            "quantity": 0,
                            "amount": 0,
                            "orders": 0
                        }
                    material_stats[material_name]["quantity"] += order.quantity or 0
                    material_stats[material_name]["amount"] += order.total_amount or 0
                    material_stats[material_name]["orders"] += 1

                return self._format_result({
                    "period": period,
                    "by_material": [
                        {
                            "material": name,
                            "total_quantity": round(stats["quantity"], 2),
                            "total_amount": round(stats["amount"], 2),
                            "avg_price": round(stats["amount"] / stats["quantity"], 2) if stats["quantity"] > 0 else 0,
                            "order_count": stats["orders"]
                        }
                        for name, stats in sorted(
                            material_stats.items(),
                            key=lambda x: x[1]["amount"],
                            reverse=True
                        )
                    ]
                })

            elif analysis_type == "category":
                # 按品类统计
                category_stats = {}
                for order in orders:
                    category = order.material.category if order.material else "未知"
                    if category not in category_stats:
                        category_stats[category] = {"count": 0, "amount": 0}
                    category_stats[category]["count"] += 1
                    category_stats[category]["amount"] += order.total_amount or 0

                total_amount = sum(s["amount"] for s in category_stats.values())

                return self._format_result({
                    "period": period,
                    "by_category": [
                        {
                            "category": cat,
                            "order_count": stats["count"],
                            "amount": round(stats["amount"], 2),
                            "percentage": round(stats["amount"] / total_amount * 100, 1) if total_amount > 0 else 0
                        }
                        for cat, stats in sorted(
                            category_stats.items(),
                            key=lambda x: x[1]["amount"],
                            reverse=True
                        )
                    ]
                })

            return self._format_error("不支持的分析类型")

        except Exception as e:
            return self._format_error(f"采购分析失败: {str(e)}")

    def query_approvals(
        self,
        status: Optional[str] = None,
        approver: Optional[str] = None,
        document_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        查询审批单据

        Args:
            status: 审批状态
            approver: 审批人
            document_type: 单据类型

        Returns:
            审批列表
        """
        try:
            query = self.db.query(Approval)

            if status:
                query = query.filter(Approval.status == status)
            if approver:
                query = query.filter(Approval.current_approver.like(f"%{approver}%"))
            if document_type:
                query = query.filter(Approval.document_type == document_type)

            query = query.order_by(Approval.submit_at.desc())
            results = query.all()

            approvals = []
            for a in results:
                approvals.append({
                    "approval_id": a.approval_id,
                    "document_type": a.document_type,
                    "document_id": a.document_id,
                    "title": a.title,
                    "amount": a.amount,
                    "status": a.status,
                    "current_approver": a.current_approver,
                    "submit_by": a.submit_by,
                    "submit_at": a.submit_at.strftime("%Y-%m-%d %H:%M") if a.submit_at else None
                })

            return self._format_result({
                "approvals": approvals,
                "total_count": len(approvals)
            })

        except Exception as e:
            return self._format_error(f"查询审批失败: {str(e)}")

    def generate_report(
        self,
        report_type: str,
        period: str = "month"
    ) -> Dict[str, Any]:
        """
        生成报表

        Args:
            report_type: 报表类型
            period: 报表周期

        Returns:
            报表数据
        """
        try:
            now = datetime.now()
            if period == "week":
                start_date = now - timedelta(days=7)
            elif period == "month":
                start_date = now.replace(day=1)
            else:  # quarter
                quarter_month = ((now.month - 1) // 3) * 3 + 1
                start_date = now.replace(month=quarter_month, day=1)

            if report_type == "purchase_summary":
                orders = self.db.query(PurchaseOrder).filter(
                    PurchaseOrder.order_date >= start_date
                ).all()

                status_stats = {}
                for order in orders:
                    status_stats[order.status] = status_stats.get(order.status, 0) + 1

                return self._format_result({
                    "report_name": "采购汇总报表",
                    "period": f"{start_date.strftime('%Y-%m-%d')} 至 {now.strftime('%Y-%m-%d')}",
                    "summary": {
                        "total_orders": len(orders),
                        "total_amount": round(sum(o.total_amount or 0 for o in orders), 2),
                        "total_quantity": round(sum(o.quantity or 0 for o in orders), 2),
                        "status_distribution": status_stats
                    }
                })

            elif report_type == "inventory_status":
                inventory_result = self.analyze_inventory("distribution")
                warning_result = self.analyze_inventory("warning")

                return self._format_result({
                    "report_name": "库存状态报表",
                    "generated_at": now.strftime("%Y-%m-%d %H:%M"),
                    "distribution": inventory_result.get("data", {}),
                    "warnings": warning_result.get("data", {})
                })

            elif report_type == "supplier_performance":
                supplier_stats = self.db.query(
                    Supplier.name,
                    Supplier.rating,
                    func.count(PurchaseOrder.po_id).label("order_count"),
                    func.sum(PurchaseOrder.total_amount).label("total_amount")
                ).join(
                    PurchaseOrder, Supplier.supplier_id == PurchaseOrder.supplier_id
                ).filter(
                    PurchaseOrder.order_date >= start_date
                ).group_by(Supplier.supplier_id).all()

                return self._format_result({
                    "report_name": "供应商绩效报表",
                    "period": f"{start_date.strftime('%Y-%m-%d')} 至 {now.strftime('%Y-%m-%d')}",
                    "suppliers": [
                        {
                            "name": row.name,
                            "rating": row.rating,
                            "order_count": row.order_count,
                            "total_amount": round(row.total_amount or 0, 2)
                        }
                        for row in supplier_stats
                    ]
                })

            return self._format_error("不支持的报表类型")

        except Exception as e:
            return self._format_error(f"生成报表失败: {str(e)}")
