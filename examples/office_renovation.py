"""Example: Office renovation estimate for a 5,000 SF tenant improvement."""

from estimator import Estimate


def main():
    est = Estimate(name="Office Renovation - 5,000 SF TI", region="southeast")
    est.set_overhead(0.10)
    est.set_profit(0.08)

    # --- Demolition & Earthwork ---
    est.add_labor("laborer", hours=80, workers=2)  # Demo crew

    # --- Framing & Drywall ---
    est.add_assembly("framed_wall_interior", quantity=3200)  # 3,200 SF of wall

    # --- Additional drywall materials ---
    est.add_material("gypsum_five_eighth_type_x", quantity=800)  # Fire-rated areas

    # --- Doors & Hardware ---
    est.add_material("door_wood_flush_3068", quantity=18)
    est.add_material("door_frame_hm_3068", quantity=18)
    est.add_material("door_hardware_commercial", quantity=18)

    # --- Finishes ---
    est.add_material("paint_primer", quantity=30)  # ~30 gal primer
    est.add_material("paint_interior_latex", quantity=45)  # ~45 gal paint
    est.add_material("carpet_commercial", quantity=3500)  # 3,500 SF carpet tile
    est.add_material("vct_tile", quantity=1500)  # 1,500 SF VCT in break room / corridors
    est.add_material("act_ceiling_2x4", quantity=5000)  # Ceiling throughout
    est.add_material("ceiling_grid_main", quantity=2500)  # Ceiling grid

    # --- Electrical ---
    est.add_material("led_troffer_2x4", quantity=85)
    est.add_material("receptacle_duplex_20a", quantity=120)
    est.add_material("switch_single_pole", quantity=40)
    est.add_material("panel_200a", quantity=1)
    est.add_material("conduit_emt_three_quarter", quantity=800)
    est.add_material("wire_12_thhn", quantity=6000)

    # --- Plumbing (break room) ---
    est.add_material("kitchen_sink_ss", quantity=1)
    est.add_material("faucet_lavatory", quantity=1)

    # --- HVAC ---
    est.add_material("diffuser_supply_2x2", quantity=24)
    est.add_material("return_grille_20x20", quantity=12)
    est.add_material("duct_flex_6", quantity=300)
    est.add_material("thermostat_programmable", quantity=4)

    # --- Labor ---
    est.add_labor("electrician", hours=280, workers=2)
    est.add_labor("electrician_apprentice", hours=280, workers=1)
    est.add_labor("plumber", hours=40, workers=1)
    est.add_labor("hvac_mechanic", hours=120, workers=1)
    est.add_labor("painter", hours=200, workers=2)
    est.add_labor("tile_setter", hours=80, workers=1)
    est.add_labor("carpenter", hours=60, workers=1)
    est.add_labor("superintendent", hours=320, workers=1)

    # --- Equipment ---
    est.add_equipment("scissor_lift_26", weeks=3)
    est.add_equipment("forklift_5k", days=5)

    # --- Print summary ---
    print(est.summarize())
    print()
    print(f"Cost per SF: ${est.grand_total() / 5000:,.2f}")


if __name__ == "__main__":
    main()
