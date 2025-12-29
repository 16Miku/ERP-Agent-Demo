"""
库存工具
提供库存查询、库存预警等功能
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from .base import BaseTool
from app.database.models import Inventory, Material


class InventoryTool(BaseTool):
    """库存工具"""

    def get_functions_schema(self) -> List[Dict]:
        """获取函数定义"""
        return [
            {
                "name": "query_inventory",
                "description": "查询物料库存信息，可按物料名称、仓库等条件筛选",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "material_name": {
                            "type": "string",
                            "description": "物料名称（支持模糊匹配），如：铜矿石、铁矿"
                        },
                        "material_id": {
                            "type": "string",
                            "description": "物料编码，如：MAT001"
                        },
                        "warehouse": {
                            "type": "string",
                            "description": "仓库名称，如：华东仓库、华北仓库"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "check_stock_warning",
                "description": "检查库存预警，查找低于安全库存的物料",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "物料类别，如：矿产原料、金属成品"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "get_inventory_summary",
                "description": "获取库存汇总统计信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "group_by": {
                            "type": "string",
                            "enum": ["warehouse", "category", "material"],
                            "description": "汇总维度：warehouse(按仓库)、category(按类别)、material(按物料)"
                        }
                    },
                    "required": []
                }
            }
        ]

    def query_inventory(
        self,
        material_name: Optional[str] = None,
        material_id: Optional[str] = None,
        warehouse: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        查询库存

        Args:
            material_name: 物料名称（模糊匹配）
            material_id: 物料编码
            warehouse: 仓库名称

        Returns:
            库存查询结果
        """
        try:
            query = self.db.query(Inventory).join(Material)

            if material_name:
                query = query.filter(Material.name.like(f"%{material_name}%"))
            if material_id:
                query = query.filter(Inventory.material_id == material_id)
            if warehouse:
                query = query.filter(Inventory.warehouse.like(f"%{warehouse}%"))

            results = query.all()

            if not results:
                return self._format_result([], "未找到匹配的库存记录")

            inventory_list = []
            total_quantity = 0

            for inv in results:
                material = inv.material
                inventory_list.append({
                    "material_id": inv.material_id,
                    "material_name": material.name if material else "未知",
                    "category": material.category if material else "未知",
                    "warehouse": inv.warehouse,
                    "quantity": inv.quantity,
                    "available_quantity": inv.available_quantity,
                    "reserved_quantity": inv.reserved_quantity,
                    "unit": material.unit if material else "吨",
                    "safety_stock": material.safety_stock if material else 0,
                    "is_low_stock": inv.quantity < (material.safety_stock if material else 0)
                })
                total_quantity += inv.quantity

            return self._format_result({
                "items": inventory_list,
                "total_records": len(inventory_list),
                "total_quantity": round(total_quantity, 2)
            })

        except Exception as e:
            return self._format_error(f"查询库存失败: {str(e)}")

    def check_stock_warning(self, category: Optional[str] = None) -> Dict[str, Any]:
        """
        检查库存预警

        Args:
            category: 物料类别

        Returns:
            库存预警结果
        """
        try:
            # 按物料汇总库存
            query = self.db.query(
                Inventory.material_id,
                func.sum(Inventory.quantity).label("total_quantity")
            ).group_by(Inventory.material_id)

            inventory_totals = {row.material_id: row.total_quantity for row in query.all()}

            # 查询物料
            material_query = self.db.query(Material)
            if category:
                material_query = material_query.filter(Material.category.like(f"%{category}%"))

            materials = material_query.all()

            warnings = []
            for material in materials:
                total_qty = inventory_totals.get(material.material_id, 0)
                if total_qty < material.safety_stock:
                    shortage = material.safety_stock - total_qty
                    warnings.append({
                        "material_id": material.material_id,
                        "material_name": material.name,
                        "category": material.category,
                        "current_stock": round(total_qty, 2),
                        "safety_stock": material.safety_stock,
                        "shortage": round(shortage, 2),
                        "shortage_rate": round((shortage / material.safety_stock) * 100, 1),
                        "unit": material.unit
                    })

            # 按缺口率排序
            warnings.sort(key=lambda x: x["shortage_rate"], reverse=True)

            return self._format_result({
                "warnings": warnings,
                "total_warnings": len(warnings)
            }, f"发现{len(warnings)}个物料库存低于安全线" if warnings else "所有物料库存正常")

        except Exception as e:
            return self._format_error(f"检查库存预警失败: {str(e)}")

    def get_inventory_summary(self, group_by: str = "warehouse") -> Dict[str, Any]:
        """
        获取库存汇总

        Args:
            group_by: 汇总维度

        Returns:
            库存汇总结果
        """
        try:
            if group_by == "warehouse":
                query = self.db.query(
                    Inventory.warehouse,
                    func.sum(Inventory.quantity).label("total_quantity"),
                    func.count(Inventory.material_id.distinct()).label("material_count")
                ).group_by(Inventory.warehouse)

                results = query.all()
                summary = [{
                    "warehouse": row.warehouse,
                    "total_quantity": round(row.total_quantity, 2),
                    "material_count": row.material_count
                } for row in results]

            elif group_by == "category":
                query = self.db.query(
                    Material.category,
                    func.sum(Inventory.quantity).label("total_quantity"),
                    func.count(Material.material_id.distinct()).label("material_count")
                ).join(Inventory).group_by(Material.category)

                results = query.all()
                summary = [{
                    "category": row.category,
                    "total_quantity": round(row.total_quantity, 2),
                    "material_count": row.material_count
                } for row in results]

            else:  # material
                query = self.db.query(
                    Material.material_id,
                    Material.name,
                    Material.category,
                    func.sum(Inventory.quantity).label("total_quantity")
                ).join(Inventory).group_by(Material.material_id)

                results = query.all()
                summary = [{
                    "material_id": row.material_id,
                    "material_name": row.name,
                    "category": row.category,
                    "total_quantity": round(row.total_quantity, 2)
                } for row in results]

            return self._format_result({
                "group_by": group_by,
                "summary": summary,
                "total_items": len(summary)
            })

        except Exception as e:
            return self._format_error(f"获取库存汇总失败: {str(e)}")
