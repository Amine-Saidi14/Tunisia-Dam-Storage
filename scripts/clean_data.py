"""Pandas equivalent of the Power Query cleaning steps.
Reads the raw CSVs in data/raw and writes clean files to data/clean.
Run: python scripts/clean_data.py
"""
import os
import pandas as pd

RAW = os.path.join("data", "raw")
OUT = os.path.join("data", "clean")
os.makedirs(OUT, exist_ok=True)

num = lambda s: pd.to_numeric(s, errors="coerce")

# dim_dam: source dam ID as key
dim = pd.read_csv(os.path.join(RAW, "dim_dam.csv")).rename(columns={
    "id_barrage_daily": "DamID", "id_master": "DamMasterID",
    "Dam_Latin": "DamNameLatin", "Dam_Arabic": "DamNameArabic",
    "Cap_tot_act": "CurrentCapacity_Mm3", "Cote_master": "Elevation_m",
    "Cap_tot_init_master": "InitialCapacity_Mm3", "Annee_prod": "YearCommissioned",
    "Coord_in_Tunisia": "CoordInTunisia"})
for c in ["Longitude", "CurrentCapacity_Mm3", "Elevation_m", "InitialCapacity_Mm3"]:
    dim[c] = num(dim[c])
dim = dim.drop_duplicates("DamID")

# Fact_DailyStorage
daily = pd.read_csv(os.path.join(RAW, "daily_barrage.csv")).drop(columns=[
    "_id", "Nom_Fr", "Nom_Ar", "Latitude", "Longitude", "Bassin_versant",
    "fonctionnel", "Cote", "Cap_tot_init"])
daily = daily.rename(columns={
    "id_barrage": "DamID", "apports": "Inflow_Mm3", "lachers": "Release_Mm3",
    "stock": "Stock_Mm3", "cumul_mensuel_apports": "MonthlyInflow_Mm3",
    "cumul_annuel_apports": "AnnualInflow_Mm3", "cumul_mensuel_lachers": "MonthlyRelease_Mm3",
    "cumul_annuel_lachers": "AnnualRelease_Mm3", "moy_mois": "AvgMonth_Mm3",
    "cumul_annee_prec": "CumulSamePeriodLastYear_Mm3", "moy_periode": "AvgPeriod_Mm3",
    "stock_annee_prec": "StockSameDateLastYear_Mm3", "Cap_tot_act": "Capacity_Mm3"})
daily["Date"] = pd.to_datetime(daily["Date"]).dt.date
for c in daily.columns.drop(["DamID", "Date"]):
    daily[c] = num(daily[c])
daily = daily.sort_values(["DamID", "Date"])

# Fact_Weather
wx = pd.read_csv(os.path.join(RAW, "weather_openmeteo.csv")).rename(columns={
    "id_barrage": "DamID", "precipitation_sum": "Precipitation_mm", "rain_sum": "Rain_mm",
    "snowfall_sum": "Snowfall_cm", "precip_hours": "PrecipitationHours",
    "temp_max": "MaxTemperature_C", "temp_min": "MinTemperature_C",
    "temp_mean": "MeanTemperature_C", "shortwave_rad": "ShortwaveRadiation_MJ_m2",
    "wind_max": "MaxWindSpeed_kmh", "gust_max": "MaxWindGust_kmh"})
wx["Date"] = pd.to_datetime(wx["Date"]).dt.date
for c in wx.columns.drop(["DamID", "Date"]):
    wx[c] = num(wx[c])

# Fact_DamYearly
yr = pd.read_csv(os.path.join(RAW, "bizerte_stock_annuel.csv")).drop(columns=["Dam_Ar_daily"])
yr = yr.rename(columns={"Annee": "Year", "id_barrage": "DamID", "Dam_Latin": "DamNameLatin",
                        "Capacite_stockage_Mm3": "Capacity_Mm3", "Quantite_stockee_Mm3": "Stock_Mm3"})
yr["Capacity_Mm3"] = num(yr["Capacity_Mm3"])
yr["Stock_Mm3"] = num(yr["Stock_Mm3"])

# Dim_Date (2025, same as the DAX table in Power BI)
dates = pd.DataFrame({"Date": pd.date_range("2025-01-01", "2025-12-31").date})
d = pd.to_datetime(dates["Date"])
dates["Year"] = d.dt.year
dates["MonthNo"] = d.dt.month
dates["Month"] = d.dt.strftime("%b")
dates["YearMonth"] = d.dt.strftime("%Y-%m")
dates["Quarter"] = "Q" + d.dt.quarter.astype(str)

# Checks
assert dim["DamID"].is_unique, "duplicate dam IDs"
assert set(daily.DamID) <= set(dim.DamID), "storage IDs missing from dim_dam"
assert set(wx.DamID) <= set(dim.DamID), "weather IDs missing from dim_dam"
assert set(yr.DamID) <= set(dim.DamID), "yearly IDs missing from dim_dam"
assert len(daily) == 3132 and daily.DamID.nunique() == 36
assert len(wx) == 4032
last = daily[daily.Date == pd.Timestamp("2025-10-12").date()]
print("Stock 12 Oct:", round(last.Stock_Mm3.sum(), 2), "(expected 645.88)")
print("Capacity 12 Oct:", round(last.Capacity_Mm3.sum(), 2), "(expected 2366.63)")

dim.to_csv(os.path.join(OUT, "dim_dam.csv"), index=False)
daily.to_csv(os.path.join(OUT, "fact_daily_storage.csv"), index=False)
wx.to_csv(os.path.join(OUT, "fact_weather.csv"), index=False)
yr.to_csv(os.path.join(OUT, "fact_dam_yearly.csv"), index=False)
dates.to_csv(os.path.join(OUT, "dim_date.csv"), index=False)
print("clean files written to", OUT)
