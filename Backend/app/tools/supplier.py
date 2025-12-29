"""
供应商工具
提供供应商查询、详情等功能
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from .base import BaseTool
from app.database.models import Supplier, PurchaseOrder


class SupplierTool(BaseTool):
    """供应商工具"""

    def get_functions_schema(self) -> List[Dict]:
        """获取函数定义"""
        return [
            {
                "name": "query_suppliers",
                "description": "查询供应商列表，可按评级、区域、名称等条件筛选",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "供应商名称（模糊匹配）"
                        },
                        "rating": {
                            "type": "string",
                            "enum": ["A", "B", "C", "D"],
                            "description": "供应商评级：A(优质)、B(合格)、C(待改进)、D(淘汰)"
                        },
                        "region": {
                            "type": "string",
                            "description": "所属区域，如：华东、华北、西南"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["正常", "暂停", "淘汰"],
                            "description": "合作状态"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_supplier_detail",
                "description": "获取供应商详细信息，包括合作记录",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "supplier_id": {
                            "type": "string",
                            "description": "供应商编码"
                        },
                        "supplier_name": {
                            "type": "string",
                            "description": "供应商名称（模糊匹配）"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_supplier_ranking",
                "description": "获取供应商排名，按采购金额或订单数量排序",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sort_by": {
                            "type": "string",
                            "enum": ["amount", "order_count"],
                            "description": "排序依据：amount(采购金额)、order_count(订单数量)"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "返回数量限制，默认10"
                        }
                    },
                    "required": []
                }
            }
        ]

    def query_suppliers(
        self,
        name: Optional[str] = None,
        rating: Optional[str] = None,
        region: Optional[str] = None,
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        查询供应商

        Args:
            name: 供应商名称
            rating: 评级
            region: 区域
            status: 合作状态

        Returns:
            供应商列表
        """
        try:
            query = self.db.query(Supplier)

            if name:
                query = query.filter(Supplier.name.like(f"%{name}%"))
            if rating:
                query = query.filter(Supplier.rating == rating)
            if region:
                query = query.filter(Supplier.region.like(f"%{region}%"))
            if status:
                query = query.filter(Supplier.cooperation_status == status)

            # 按评级排序
            query = query.order_by(Supplier.rating)

            results = query.all()

            suppliers = []
            for s in results:
                suppliers.append({
                    "supplier_id": s.supplier_id,
                    "name": s.name,
                    "short_name": s.short_name,
                    "rating": s.rating,
                    "rating_desc": self._get_rating_desc(s.rating),
                    "region": s.region,
                    "contact_person": s.contact_person,
                    "contact_phone": s.contact_phone,
                    "status": s.cooperation_status
                })

            return self._format_result({
                "suppliers": suppliers,
                "total_count": len(suppliers)
            })

        except Exception as e:
            return self._format_error(f"查询供应商失败: {str(e)}")

    def get_supplier_detail(
        self,
        supplier_id: Optional[str] = None,
        supplier_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取供应商详情

        Args:
            supplier_id: 供应商编码
            supplier_name: 供应商名称

        Returns:
            供应商详情
        """
        try:
            query = self.db.query(Supplier)

            if supplier_id:
                query = query.filter(Supplier.supplier_id == supplier_id)
            elif supplier_name:
                query = query.filter(Supplier.name.like(f"%{supplier_name}%"))
            else:
                return self._format_error("请提供供应商编码或名称")

            supplier = query.first()

            if not supplier:
                return self._format_error("未找到指定供应商")

            # 查询采购记录统计
            order_stats = self.db.query(
                func.count(PurchaseOrder.po_id).label("order_count"),
                func.sum(PurchaseOrder.total_amount).label("total_amount"),
                func.sum(PurchaseOrder.quantity).label("total_quantity")
            ).filter(
                PurchaseOrder.supplier_id == supplier.supplier_id
            ).first()

            detail = {
                "supplier_id": supplier.supplier_id,
                "name": supplier.name,
                "short_name": supplier.short_name,
                "rating": supplier.rating,
                "rating_desc": self._get_rating_desc(supplier.rating),
                "contact": {
                    "person": supplier.contact_person,
                    "phone": supplier.contact_phone,
                    "email": supplier.email
                },
                "address": supplier.address,
                "region": supplier.region,
                "business_scope": supplier.business_scope,
                "status": supplier.cooperation_status,
                "statistics": {
                    "order_count": order_stats.order_count or 0,
                    "total_amount": round(order_stats.total_amount or 0, 2),
                    "total_quantity": round(order_stats.total_quantity or 0, 2)
                }
            }

            return self._format_result(detail)

        except Exception as e:
            return self._format_error(f"获取供应商详情失败: {str(e)}")

    def get_supplier_ranking(
        self,
        sort_by: str = "amount",
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        获取供应商排名

        Args:
            sort_by: 排序依据
            limit: 返回数量

        Returns:
            排名结果
        """
        try:
            if sort_by == "amount":
                query = self.db.query(
                    Supplier,
                    func.sum(PurchaseOrder.total_amount).label("total_amount"),
                    func.count(PurchaseOrder.po_id).label("order_count")
                ).join(
                    PurchaseOrder, Supplier.supplier_id == PurchaseOrder.supplier_id
                ).group_by(Supplier.supplier_id).order_by(
                    func.sum(PurchaseOrder.total_amount).desc()
                ).limit(limit)
            else:  # order_count
                query = self.db.query(
                    Supplier,
                    func.sum(PurchaseOrder.total_amount).label("total_amount"),
                    func.count(PurchaseOrder.po_id).label("order_count")
                ).join(
                    PurchaseOrder, Supplier.supplier_id == PurchaseOrder.supplier_id
                ).group_by(Supplier.supplier_id).order_by(
                    func.count(PurchaseOrder.po_id).desc()
                ).limit(limit)

            results = query.all()

            ranking = []
            for i, (supplier, total_amount, order_count) in enumerate(results, 1):
                ranking.append({
                    "rank": i,
                    "supplier_id": supplier.supplier_id,
                    "name": supplier.name,
                    "rating": supplier.rating,
                    "region": supplier.region,
                    "total_amount": round(total_amount or 0, 2),
                    "order_count": order_count or 0
                })

            return self._format_result({
                "sort_by": "采购金额" if sort_by == "amount" else "订单数量",
                "ranking": ranking,
                "total_count": len(ranking)
            })

        except Exception as e:
            return self._format_error(f"获取供应商排名失败: {str(e)}")

    def _get_rating_desc(self, rating: str) -> str:
        """获取评级描述"""
        rating_map = {
            "A": "优质供应商",
            "B": "合格供应商",
            "C": "待改进供应商",
            "D": "淘汰供应商"
        }
        return rating_map.get(rating, "未知")
