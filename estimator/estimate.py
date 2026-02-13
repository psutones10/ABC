from estimator.data_loader import DataLoader


class LineItem:
    """A single line item in an estimate."""

    def __init__(self, category, item_id, description, quantity, unit, unit_cost, extended_cost):
        self.category = category
        self.item_id = item_id
        self.description = description
        self.quantity = quantity
        self.unit = unit
        self.unit_cost = unit_cost
        self.extended_cost = extended_cost

    def to_dict(self):
        return {
            "category": self.category,
            "item_id": self.item_id,
            "description": self.description,
            "quantity": self.quantity,
            "unit": self.unit,
            "unit_cost": round(self.unit_cost, 2),
            "extended_cost": round(self.extended_cost, 2),
        }


class Estimate:
    """Build a construction cost estimate."""

    def __init__(self, name, region=None, data_dir=None):
        self.name = name
        self.region = region
        self.loader = DataLoader(data_dir)
        self.line_items = []
        self.overhead_pct = 0.10
        self.profit_pct = 0.10
        self._region_data = None
        if region:
            self._region_data = self.loader.get_region(region)

    def _apply_region_factor(self, cost, factor_key):
        if self._region_data:
            return cost * self._region_data[factor_key]
        return cost

    def add_material(self, material_id, quantity, unit=None, include_waste=True):
        """Add a material line item to the estimate."""
        mat = self.loader.get_material(material_id)
        unit_cost = mat["unit_cost"]
        if include_waste:
            quantity = quantity * (1 + mat["waste_factor"])
        unit_cost = self._apply_region_factor(unit_cost, "material_factor")
        extended = quantity * unit_cost
        item = LineItem(
            category="material",
            item_id=material_id,
            description=mat["description"],
            quantity=round(quantity, 2),
            unit=unit or mat["unit"],
            unit_cost=round(unit_cost, 2),
            extended_cost=round(extended, 2),
        )
        self.line_items.append(item)
        return item

    def add_labor(self, trade_id, hours, workers=1, include_burden=True):
        """Add a labor line item to the estimate."""
        trade = self.loader.get_labor(trade_id)
        hourly_rate = trade["hourly_rate"]
        if include_burden:
            hourly_rate *= self.loader.get_labor_burden_factor()
        hourly_rate = self._apply_region_factor(hourly_rate, "labor_factor")
        total_hours = hours * workers
        extended = total_hours * hourly_rate
        item = LineItem(
            category="labor",
            item_id=trade_id,
            description=trade["description"],
            quantity=round(total_hours, 2),
            unit="hr",
            unit_cost=round(hourly_rate, 2),
            extended_cost=round(extended, 2),
        )
        self.line_items.append(item)
        return item

    def add_equipment(self, equipment_id, days=0, weeks=0, months=0, include_mobilization=True):
        """Add an equipment line item to the estimate."""
        equip = self.loader.get_equipment(equipment_id)
        cost = 0.0
        if months > 0 and equip["monthly_rate"]:
            cost += months * equip["monthly_rate"]
        if weeks > 0 and equip["weekly_rate"]:
            cost += weeks * equip["weekly_rate"]
        if days > 0:
            cost += days * equip["daily_rate"]
        if include_mobilization:
            cost += equip["mobilization"]
        cost = self._apply_region_factor(cost, "equipment_factor")
        duration_parts = []
        if months > 0:
            duration_parts.append(f"{months}mo")
        if weeks > 0:
            duration_parts.append(f"{weeks}wk")
        if days > 0:
            duration_parts.append(f"{days}d")
        duration_str = " ".join(duration_parts) or "0d"

        item = LineItem(
            category="equipment",
            item_id=equipment_id,
            description=equip["description"],
            quantity=1,
            unit=duration_str,
            unit_cost=round(cost, 2),
            extended_cost=round(cost, 2),
        )
        self.line_items.append(item)
        return item

    def add_assembly(self, assembly_id, quantity):
        """Add a pre-built assembly line item to the estimate."""
        asm = self.loader.get_assembly(assembly_id)
        mat_cost = self._apply_region_factor(asm["material_cost"], "material_factor")
        lab_cost = self._apply_region_factor(asm["labor_cost"], "labor_factor")
        eq_cost = self._apply_region_factor(asm["equipment_cost"], "equipment_factor")
        unit_cost = mat_cost + lab_cost + eq_cost
        extended = quantity * unit_cost
        item = LineItem(
            category="assembly",
            item_id=assembly_id,
            description=asm["description"],
            quantity=quantity,
            unit=asm["unit"],
            unit_cost=round(unit_cost, 2),
            extended_cost=round(extended, 2),
        )
        self.line_items.append(item)
        return item

    def set_overhead(self, pct):
        """Set overhead percentage (e.g. 0.10 for 10%)."""
        self.overhead_pct = pct

    def set_profit(self, pct):
        """Set profit percentage (e.g. 0.10 for 10%)."""
        self.profit_pct = pct

    def subtotal(self):
        return sum(item.extended_cost for item in self.line_items)

    def subtotal_by_category(self):
        totals = {}
        for item in self.line_items:
            totals.setdefault(item.category, 0.0)
            totals[item.category] += item.extended_cost
        return {k: round(v, 2) for k, v in totals.items()}

    def overhead_amount(self):
        return round(self.subtotal() * self.overhead_pct, 2)

    def profit_amount(self):
        return round((self.subtotal() + self.overhead_amount()) * self.profit_pct, 2)

    def grand_total(self):
        sub = self.subtotal()
        overhead = sub * self.overhead_pct
        profit = (sub + overhead) * self.profit_pct
        return round(sub + overhead + profit, 2)

    def summarize(self):
        """Return a formatted string summary of the estimate."""
        lines = []
        lines.append(f"{'=' * 70}")
        lines.append(f"  CONSTRUCTION COST ESTIMATE: {self.name.upper()}")
        if self.region:
            lines.append(f"  Region: {self._region_data['name']}")
        lines.append(f"{'=' * 70}")
        lines.append("")

        by_cat = {}
        for item in self.line_items:
            by_cat.setdefault(item.category, []).append(item)

        category_labels = {
            "material": "MATERIALS",
            "labor": "LABOR",
            "equipment": "EQUIPMENT",
            "assembly": "ASSEMBLIES",
        }

        for cat in ["material", "labor", "equipment", "assembly"]:
            items = by_cat.get(cat, [])
            if not items:
                continue
            lines.append(f"  {category_labels[cat]}")
            lines.append(f"  {'-' * 66}")
            for item in items:
                desc = item.description[:40].ljust(40)
                qty = f"{item.quantity} {item.unit}".ljust(14)
                cost = f"${item.extended_cost:>12,.2f}"
                lines.append(f"    {desc} {qty} {cost}")
            cat_total = sum(i.extended_cost for i in items)
            lines.append(f"    {'Subtotal:':54s} ${cat_total:>12,.2f}")
            lines.append("")

        sub = self.subtotal()
        overhead = self.overhead_amount()
        profit = self.profit_amount()
        total = self.grand_total()

        lines.append(f"  {'=' * 66}")
        lines.append(f"    {'Direct Cost Subtotal:':54s} ${sub:>12,.2f}")
        lines.append(f"    {f'Overhead ({self.overhead_pct:.0%}):':54s} ${overhead:>12,.2f}")
        lines.append(f"    {f'Profit ({self.profit_pct:.0%}):':54s} ${profit:>12,.2f}")
        lines.append(f"  {'=' * 66}")
        lines.append(f"    {'GRAND TOTAL:':54s} ${total:>12,.2f}")
        lines.append(f"  {'=' * 66}")

        return "\n".join(lines)
