import re

from ..common import get_rivals_for_model
from ..db import db_session

# Canonical TATA trim hierarchy (modern persona trims + legacy XE/XM/XT/XZ)
TRIM_FAMILIES: list[tuple[str, str]] = [
    ("Smart", r"\bsmart\b"),
    ("Pure", r"\bpure\b"),
    ("Adventure", r"\badventure\b"),
    ("Creative", r"\bcreative\b"),
    ("Fearless", r"\bfearless\b"),
    ("Accomplished", r"\baccomplished\b"),
    ("Empowered", r"\bempowered\b"),
    ("XE", r"\bxe\b"),
    ("XM", r"\bxm[a]?\b"),
    ("XT", r"\bxt[a]?\b"),
    ("XZ", r"\bxz[a]?\b"),
]

NON_FEATURE_VALUES = {
    "",
    "no",
    "na",
    "n/a",
    "not available",
    "none",
    "null",
    "-",
    "--",
    "0",
}

MAX_FEATURES_PER_CARD = 5
HYGIENE_THRESHOLD = 0.75

# Strictly consumer feature categories (excludes technical specifications like
# Engine & Transmission, Fuel & Performance, Suspension/Steering/Brakes,
# Dimensions & Capacity, and Charging)
FEATURE_CATEGORIES: tuple[str, ...] = (
    "Comfort & Convenience",
    "Interior",
    "Exterior",
    "Safety",
    "Entertainment & Communication",
    "ADAS Feature",
    "Advance Internet Feature",
)


def _has_feature(value: object) -> bool:
    """Return True when a variant_features value indicates the feature is present."""
    if value is None:
        return False
    return str(value).strip().lower() not in NON_FEATURE_VALUES


def _format_lakhs(value: float) -> str:
    """Format a price in Lakhs with exactly 2 decimal places."""
    return f"{round(value, 2):.2f}"


def _extract_trim_family(variant_name: str) -> tuple[int, str, bool]:
    """Return (sort_order, base_trim_name, has_plus) for a variant name."""
    low = variant_name.lower()
    has_plus = bool(re.search(r"\bplus\b", low))
    for order, (label, pattern) in enumerate(TRIM_FAMILIES):
        if re.search(pattern, low):
            return order, label, has_plus
    return len(TRIM_FAMILIES), variant_name, has_plus


def get_tata_models(vehicle_type: str = "ICE") -> list[dict]:
    """Return live TATA car models filtered by vehicle type (ICE or EV)."""
    normalized_type = vehicle_type.strip().upper()
    query = """
        SELECT
            cm.model_id,
            cm.model_name,
            COALESCE(s.segment_name, '') AS segment_name,
            vt.type_name AS vehicle_type
        FROM car_models cm
        JOIN companies c ON cm.company_id = c.company_id
        JOIN vehicle_types vt ON cm.vehicle_type_id = vt.vehicle_type_id
        LEFT JOIN segments s ON cm.segment_id = s.segment_id
        WHERE UPPER(c.company_name) = 'TATA'
          AND UPPER(vt.type_name) = ?
        ORDER BY cm.model_name ASC
    """
    with db_session() as conn:
        rows = conn.execute(query, (normalized_type,)).fetchall()
    return [dict(row) for row in rows]


def get_competitors_for_model(model_name: str, vehicle_type: str = "ICE") -> list[dict]:
    """Return mapped competitors for a TATA model, enriched with live DB metadata."""
    normalized_type = vehicle_type.strip().upper()
    rivals = get_rivals_for_model(model_name.strip(), normalized_type)
    if not rivals:
        return []

    placeholders = ",".join("?" for _ in rivals)
    query = f"""
        SELECT
            cm.model_id,
            cm.model_name,
            c.company_name,
            COALESCE(s.segment_name, '') AS segment_name,
            vt.type_name AS vehicle_type
        FROM car_models cm
        JOIN companies c ON cm.company_id = c.company_id
        JOIN vehicle_types vt ON cm.vehicle_type_id = vt.vehicle_type_id
        LEFT JOIN segments s ON cm.segment_id = s.segment_id
        WHERE UPPER(c.company_name) != 'TATA'
          AND UPPER(vt.type_name) = ?
          AND LOWER(cm.model_name) IN ({placeholders})
    """
    params = [normalized_type, *(r.lower() for r in rivals)]
    with db_session() as conn:
        rows = conn.execute(query, params).fetchall()

    by_name = {row["model_name"].lower(): dict(row) for row in rows}
    result: list[dict] = []
    for rival_name in rivals:
        matched = by_name.get(rival_name.lower())
        if matched:
            result.append({**matched, "in_db": True})
        else:
            result.append(
                {
                    "model_id": None,
                    "model_name": rival_name,
                    "company_name": None,
                    "segment_name": "",
                    "vehicle_type": normalized_type,
                    "in_db": False,
                }
            )
    return result


def get_price_buckets_for_model(
    model_name: str, vehicle_type: str = "ICE"
) -> list[dict]:
    """Group a TATA model's live variants by main trim family with hygiene & over-spec features."""
    normalized_type = vehicle_type.strip().upper()
    clean_model = model_name.strip()

    variants_query = """
        SELECT v.variant_id, v.variant_name, v.price_lakhs
        FROM variants v
        JOIN car_models cm ON v.model_id = cm.model_id
        JOIN companies c ON cm.company_id = c.company_id
        JOIN vehicle_types vt ON cm.vehicle_type_id = vt.vehicle_type_id
        WHERE UPPER(c.company_name) = 'TATA'
          AND LOWER(cm.model_name) = LOWER(?)
          AND UPPER(vt.type_name) = ?
          AND v.price_lakhs IS NOT NULL
          AND v.price_lakhs > 0
        ORDER BY v.price_lakhs ASC
    """

    category_placeholders = ",".join("?" for _ in FEATURE_CATEGORIES)

    tata_features_query = f"""
        SELECT v.variant_id, f.feature_id, f.feature_name, vf.feature_value
        FROM variants v
        JOIN car_models cm ON v.model_id = cm.model_id
        JOIN companies c ON cm.company_id = c.company_id
        JOIN vehicle_types vt ON cm.vehicle_type_id = vt.vehicle_type_id
        JOIN variant_features vf ON v.variant_id = vf.variant_id
        JOIN features f ON vf.feature_id = f.feature_id
        JOIN feature_categories fc ON f.category_id = fc.category_id
        WHERE UPPER(c.company_name) = 'TATA'
          AND LOWER(cm.model_name) = LOWER(?)
          AND UPPER(vt.type_name) = ?
          AND v.price_lakhs IS NOT NULL
          AND v.price_lakhs > 0
          AND fc.category_name IN ({category_placeholders})
    """

    competitors = [
        c for c in get_competitors_for_model(clean_model, normalized_type) if c["in_db"]
    ]
    comp_ids = [c["model_id"] for c in competitors]

    with db_session() as conn:
        variant_rows = conn.execute(
            variants_query, (clean_model, normalized_type)
        ).fetchall()
        if not variant_rows:
            return []

        tata_feat_rows = conn.execute(
            tata_features_query, (clean_model, normalized_type, *FEATURE_CATEGORIES)
        ).fetchall()

        comp_feat_rows = []
        if comp_ids:
            placeholders = ",".join("?" for _ in comp_ids)
            comp_features_query = f"""
                SELECT cm.model_id, v.price_lakhs, f.feature_id, f.feature_name, vf.feature_value
                FROM variants v
                JOIN car_models cm ON v.model_id = cm.model_id
                JOIN variant_features vf ON v.variant_id = vf.variant_id
                JOIN features f ON vf.feature_id = f.feature_id
                JOIN feature_categories fc ON f.category_id = fc.category_id
                WHERE cm.model_id IN ({placeholders})
                  AND v.price_lakhs IS NOT NULL
                  AND v.price_lakhs > 0
                  AND fc.category_name IN ({category_placeholders})
            """
            comp_feat_rows = conn.execute(
                comp_features_query, (*comp_ids, *FEATURE_CATEGORIES)
            ).fetchall()

    # Map TATA variant_id -> feature_id -> bool
    feature_names: dict[int, str] = {}
    tata_variant_feats: dict[int, dict[int, bool]] = {}
    for row in tata_feat_rows:
        fid = int(row["feature_id"])
        feature_names[fid] = str(row["feature_name"])
        vid = int(row["variant_id"])
        tata_variant_feats.setdefault(vid, {})[fid] = _has_feature(row["feature_value"])

    for row in comp_feat_rows:
        feature_names[int(row["feature_id"])] = str(row["feature_name"])

    # Group TATA variants by main trim family
    grouped: dict[tuple[int, str], dict] = {}
    for row in variant_rows:
        vid = int(row["variant_id"])
        vname = str(row["variant_name"])
        price = float(row["price_lakhs"])
        order, base_trim, has_plus = _extract_trim_family(vname)
        key = (order, base_trim)
        if key not in grouped:
            grouped[key] = {
                "variant_ids": [],
                "prices": [],
                "has_base": False,
                "has_plus": False,
            }
        grouped[key]["variant_ids"].append(vid)
        grouped[key]["prices"].append(price)
        if has_plus:
            grouped[key]["has_plus"] = True
        else:
            grouped[key]["has_base"] = True

    buckets: list[dict] = []
    for idx, ((_order, base_trim), info) in enumerate(
        sorted(grouped.items(), key=lambda item: item[0][0]), start=1
    ):
        prices = info["prices"]
        low = round(min(prices), 2)
        high = round(max(prices), 2)
        if info["has_base"] and info["has_plus"]:
            trim_display = f"{base_trim} / {base_trim}+"
        elif info["has_plus"] and not info["has_base"]:
            trim_display = f"{base_trim}+"
        else:
            trim_display = base_trim

        price_label = (
            f"₹{_format_lakhs(low)} L"
            if low == high
            else f"₹{_format_lakhs(low)} - ₹{_format_lakhs(high)} L"
        )

        # Aggregate TATA features available in this trim/price range
        tata_has_map: dict[int, bool] = {}
        for vid in info["variant_ids"]:
            for fid, present in tata_variant_feats.get(vid, {}).items():
                if present:
                    tata_has_map[fid] = True
                elif fid not in tata_has_map:
                    tata_has_map[fid] = False

        # Aggregate competitor features per competitor model within [low, high]
        comp_by_model: dict[int, dict[int, bool]] = {}
        for row in comp_feat_rows:
            c_price = float(row["price_lakhs"])
            if low <= c_price <= high:
                mid = int(row["model_id"])
                fid = int(row["feature_id"])
                model_feats = comp_by_model.setdefault(mid, {})
                if _has_feature(row["feature_value"]):
                    model_feats[fid] = True
                elif fid not in model_feats:
                    model_feats[fid] = False

        missing_hygiene: list[str] = []
        over_specs: list[str] = []
        n_comps = len(comp_by_model)

        if n_comps > 0:
            all_fids = set(tata_has_map.keys())
            for fdict in comp_by_model.values():
                all_fids.update(fdict.keys())

            hygiene_candidates: list[tuple[float, int, str]] = []
            overspec_candidates: list[tuple[int, str]] = []

            for fid in all_fids:
                tata_has = tata_has_map.get(fid, False)
                comp_has_count = sum(
                    1 for fdict in comp_by_model.values() if fdict.get(fid, False)
                )
                ratio = comp_has_count / n_comps
                if not tata_has and ratio >= HYGIENE_THRESHOLD:
                    hygiene_candidates.append((-ratio, fid, feature_names[fid]))
                elif tata_has and comp_has_count == 0:
                    overspec_candidates.append((fid, feature_names[fid]))

            hygiene_candidates.sort(key=lambda item: (item[0], item[1]))
            overspec_candidates.sort(key=lambda item: item[0])

            missing_hygiene = [
                item[2] for item in hygiene_candidates[:MAX_FEATURES_PER_CARD]
            ]
            over_specs = [
                item[1] for item in overspec_candidates[:MAX_FEATURES_PER_CARD]
            ]

        buckets.append(
            {
                "bucket_index": idx,
                "trim_name": trim_display,
                "min_price": low,
                "max_price": high,
                "label": price_label,
                "variant_count": len(prices),
                "missing_hygiene": missing_hygiene,
                "over_specs": over_specs,
            }
        )
    return buckets
