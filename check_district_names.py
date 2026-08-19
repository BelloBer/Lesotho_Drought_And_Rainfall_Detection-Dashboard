"""Verifies DimDistrict names match the fact table exactly.A silent
mismatch here (e.g. curly vs straight apostrophe) would break the Power BI
relationship without any obvious error."""
import pandas as pd

DIM_DISTRICT_NAMES = {
    "Maseru", "Berea", "Leribe", "Butha-Buthe", "Mokhotlong",
    "Thaba-Tseka", "Qacha's Nek", "Quthing", "Mohale's Hoek", "Mafeteng",
}

def check(fact_csv="lesotho_full_context.csv"):
    df = pd.read_csv(fact_csv)
    fact_names = set(df["district"].unique())
    missing_from_dim = fact_names - DIM_DISTRICT_NAMES
    missing_from_fact = DIM_DISTRICT_NAMES - fact_names
    if missing_from_dim:
        print("⚠️ In fact table but NOT in DimDistrict (relationship will break for these):", missing_from_dim)
    if missing_from_fact:
        print("ℹ️ In DimDistrict but not in fact table (harmless, just unused):", missing_from_fact)
    if not missing_from_dim and not missing_from_fact:
        print("✅ All district names match exactly.")

if __name__ == "__main__":
    # Offline test with a deliberately mismatched name to prove detection works
    import io
    sample = "district,year,month\nMaseru,2025,1\nQacha\u2019s Nek,2025,1\n"  # curly apostrophe
    df = pd.read_csv(io.StringIO(sample))
    fact_names = set(df["district"].unique())
    missing = fact_names - DIM_DISTRICT_NAMES
    print("Test: deliberately mismatched apostrophe should be flagged:")
    print("Missing:", missing)
