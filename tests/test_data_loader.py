from estimator.data_loader import DataLoader


def test_load_materials():
    loader = DataLoader()
    materials = loader.list_materials()
    assert len(materials) > 0
    assert "concrete_3000psi" in materials


def test_get_material():
    loader = DataLoader()
    mat = loader.get_material("concrete_3000psi")
    assert mat["unit"] == "cy"
    assert mat["unit_cost"] > 0
    assert "waste_factor" in mat


def test_load_labor():
    loader = DataLoader()
    trades = loader.list_labor()
    assert len(trades) > 0
    assert "carpenter" in trades


def test_get_labor():
    loader = DataLoader()
    trade = loader.get_labor("carpenter")
    assert trade["hourly_rate"] > 0
    assert trade["overtime_multiplier"] == 1.5


def test_labor_burden_factor():
    loader = DataLoader()
    factor = loader.get_labor_burden_factor()
    assert factor > 1.0


def test_load_equipment():
    loader = DataLoader()
    equipment = loader.list_equipment()
    assert len(equipment) > 0
    assert "backhoe_medium" in equipment


def test_get_equipment():
    loader = DataLoader()
    equip = loader.get_equipment("backhoe_medium")
    assert equip["daily_rate"] > 0
    assert equip["mobilization"] >= 0


def test_load_regions():
    loader = DataLoader()
    regions = loader.list_regions()
    assert len(regions) > 0
    assert "southeast" in regions


def test_get_region():
    loader = DataLoader()
    region = loader.get_region("southeast")
    assert "material_factor" in region
    assert "labor_factor" in region
    assert "equipment_factor" in region


def test_load_assemblies():
    loader = DataLoader()
    assemblies = loader.list_assemblies()
    assert len(assemblies) > 0
    assert "slab_on_grade_4" in assemblies


def test_get_assembly():
    loader = DataLoader()
    asm = loader.get_assembly("slab_on_grade_4")
    assert asm["total_cost"] > 0
    assert "components" in asm
