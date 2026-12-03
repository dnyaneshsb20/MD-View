ICE_MAPPING: dict[str, list[str]] = {
    "Punch": ["Exter", "Fronx", "Kiger", "Magnite", "Urban Cruiser Taisor"],
    "Nexon": ["Brezza", "Venue", "Sonet", "3XO"],
    "Curvv": [
        "Creta",
        "Seltos",
        "Grand Vitara",
        "Urban Cruiser Hyryder",
        "Elevate",
        "Kushaq",
        "Taigun",
        "Astor",
        "Victoris",
    ],
    "Sierra": [
        "Duster",
        "Seltos",
        "Creta",
        "Kushaq",
        "Taigun",
        "Grand Vitara",
        "Urban Cruiser Hyryder",
        "Victoris",
    ],
    "Altroz": ["Baleno", "i20", "i20 N Line", "Glanza"],
    "Harrier": ["XUV700", "Scorpio-N", "Compass", "Tucson"],
    "Safari": ["Alcazar", "Hector Plus", "XUV 7XO", "Scorpio-N"],
    "Tiago": ["Wagon R", "Grand i10 Nios", "Celerio", "Swift"],
    "Tigor": ["Dzire", "Aura", "Amaze"],
    "Aeris": ["Dzire", "Aura", "Amaze"],
}

EV_MAPPING: dict[str, list[str]] = {
    "Punch.ev": ["ë-C3", "e-C3", "C3"],
    "Nexon.ev": ["XUV400", "ZS EV", "XUV 3XO"],
    "Curvv.ev": ["BE 6", "Kona Electric", "Windsor EV", "e Vitara", "Creta Electric"],
    "Sierra.ev": [
        "BE 6",
        "Creta Electric",
        "e Vitara",
        "Urban Cruiser Ebella",
        "ZS EV",
        "VF6",
    ],
    "Tiago.ev": ["Comet EV"],
    "Harrier.ev": ["XEV 9e", "VF7", "Atto 3"],
    "Tigor.ev": [],
}


def get_rivals_for_model(model_name: str, vehicle_type: str = "ICE") -> list[str]:
    """Return mapped rival model names for a TATA model and vehicle type."""
    mapping = ICE_MAPPING if vehicle_type.strip().upper() == "ICE" else EV_MAPPING
    return mapping.get(model_name, [])
