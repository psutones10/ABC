import pytest
from estimator import Estimate


def test_add_material():
    est = Estimate(name="Test")
    item = est.add_material("concrete_3000psi", quantity=100)
    assert item.category == "material"
    assert item.extended_cost > 0


def test_add_material_with_waste():
    est = Estimate(name="Test")
    item = est.add_material("concrete_3000psi", quantity=100, include_waste=True)
    # With 5% waste, quantity should be 105
    assert item.quantity == 105.0


def test_add_material_without_waste():
    est = Estimate(name="Test")
    item = est.add_material("concrete_3000psi", quantity=100, include_waste=False)
    assert item.quantity == 100


def test_add_labor():
    est = Estimate(name="Test")
    item = est.add_labor("carpenter", hours=40)
    assert item.category == "labor"
    assert item.extended_cost > 0


def test_add_labor_with_workers():
    est = Estimate(name="Test")
    item = est.add_labor("carpenter", hours=40, workers=3)
    assert item.quantity == 120  # 40 hours * 3 workers


def test_add_labor_with_burden():
    est = Estimate(name="Test")
    item_burden = est.add_labor("carpenter", hours=1, include_burden=True)
    est2 = Estimate(name="Test2")
    item_no_burden = est2.add_labor("carpenter", hours=1, include_burden=False)
    assert item_burden.unit_cost > item_no_burden.unit_cost


def test_add_equipment():
    est = Estimate(name="Test")
    item = est.add_equipment("backhoe_medium", days=5)
    assert item.category == "equipment"
    assert item.extended_cost > 0


def test_add_equipment_mobilization():
    est = Estimate(name="Test")
    item_with = est.add_equipment("backhoe_medium", days=1, include_mobilization=True)
    est2 = Estimate(name="Test2")
    item_without = est2.add_equipment("backhoe_medium", days=1, include_mobilization=False)
    assert item_with.extended_cost > item_without.extended_cost


def test_add_assembly():
    est = Estimate(name="Test")
    item = est.add_assembly("slab_on_grade_4", quantity=1000)
    assert item.category == "assembly"
    assert item.extended_cost > 0


def test_regional_adjustment():
    est_base = Estimate(name="Base")
    item_base = est_base.add_material("concrete_3000psi", quantity=100, include_waste=False)

    est_pacific = Estimate(name="Pacific", region="pacific")
    item_pacific = est_pacific.add_material("concrete_3000psi", quantity=100, include_waste=False)

    # Pacific region material_factor is 1.15, so should be higher
    assert item_pacific.extended_cost > item_base.extended_cost


def test_subtotal():
    est = Estimate(name="Test")
    est.add_material("concrete_3000psi", quantity=10, include_waste=False)
    est.add_labor("laborer", hours=8, include_burden=False)
    assert est.subtotal() > 0


def test_subtotal_by_category():
    est = Estimate(name="Test")
    est.add_material("concrete_3000psi", quantity=10, include_waste=False)
    est.add_labor("laborer", hours=8, include_burden=False)
    totals = est.subtotal_by_category()
    assert "material" in totals
    assert "labor" in totals


def test_overhead_and_profit():
    est = Estimate(name="Test")
    est.add_material("concrete_3000psi", quantity=100, include_waste=False)
    est.set_overhead(0.10)
    est.set_profit(0.10)
    sub = est.subtotal()
    overhead = est.overhead_amount()
    profit = est.profit_amount()
    total = est.grand_total()
    assert overhead == round(sub * 0.10, 2)
    assert profit == round((sub + overhead) * 0.10, 2)
    assert total == round(sub + overhead + profit, 2)


def test_grand_total_greater_than_subtotal():
    est = Estimate(name="Test")
    est.add_material("concrete_3000psi", quantity=100, include_waste=False)
    est.set_overhead(0.10)
    est.set_profit(0.10)
    assert est.grand_total() > est.subtotal()


def test_summarize_returns_string():
    est = Estimate(name="Test Project")
    est.add_material("concrete_3000psi", quantity=50)
    est.add_labor("carpenter", hours=40)
    summary = est.summarize()
    assert isinstance(summary, str)
    assert "TEST PROJECT" in summary
    assert "GRAND TOTAL" in summary


def test_invalid_material_raises():
    est = Estimate(name="Test")
    with pytest.raises(KeyError):
        est.add_material("nonexistent_material", quantity=1)


def test_invalid_trade_raises():
    est = Estimate(name="Test")
    with pytest.raises(KeyError):
        est.add_labor("nonexistent_trade", hours=1)


def test_line_item_to_dict():
    est = Estimate(name="Test")
    item = est.add_material("concrete_3000psi", quantity=10, include_waste=False)
    d = item.to_dict()
    assert d["category"] == "material"
    assert d["item_id"] == "concrete_3000psi"
    assert "extended_cost" in d
