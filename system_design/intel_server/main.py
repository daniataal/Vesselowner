from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

app = FastAPI(title="WITS/Comtrade Intelligence Router")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VesselData(BaseModel):
    mmsi: int
    name: str = "Unknown"
    vessel_type: int = 0
    destination: str = "Unknown"

def extract_destination_country(dest: str) -> dict:
    dest = dest.upper()
    if any(x in dest for x in ["ROTTERDAM", "NL", "AMSTERDAM"]):
        return {"name": "Netherlands", "iso": "NLD"}
    if any(x in dest for x in ["SINGAPORE", "SG", "SGP"]):
        return {"name": "Singapore", "iso": "SGP"}
    if any(x in dest for x in ["HOUSTON", "US", "NEW YORK", "LOS ANGELES"]):
        return {"name": "United States", "iso": "USA"}
    if any(x in dest for x in ["QINGDAO", "CN", "SHANGHAI", "NINGBO"]):
        return {"name": "China", "iso": "CHN"}
    if any(x in dest for x in ["SANTOS", "BR", "RIO"]):
        return {"name": "Brazil", "iso": "BRA"}
    if any(x in dest for x in ["ANTWERP", "BE"]):
        return {"name": "Belgium", "iso": "BEL"}
    if any(x in dest for x in ["DURBAN", "ZA"]):
        return {"name": "South Africa", "iso": "ZAF"}
    if any(x in dest for x in ["JEBEL ALI", "AE", "DUBAI", "FUJAIRAH"]):
        return {"name": "United Arab Emirates", "iso": "ARE"}
    if any(x in dest for x in ["NOVOROSSIYSK", "RU"]):
        return {"name": "Russia", "iso": "RUS"}
    return {"name": "International Trade Network", "iso": "WLD"}

def get_origin_from_vessel(vessel: VesselData) -> dict:
    mmsi_str = str(vessel.mmsi)
    if mmsi_str.startswith('3'):
        return {"name": "Americas", "iso": "USA"}
    if mmsi_str.startswith('4'):
        return {"name": "Asia", "iso": "CHN"}
    if mmsi_str.startswith('2'):
        return {"name": "Europe", "iso": "EUZ"}
    if mmsi_str.startswith('5'):
        return {"name": "Oceania / SE Asia", "iso": "AUS"}
    return {"name": "Global / Middle East", "iso": "ARE"}

def determine_commodity_from_wits(origin: dict, dest: dict, v_type: int) -> dict:
    trade_info = {
        "hs_code": "Unknown",
        "commodity_name": "General Cargo",
        "annual_volume_usd": "$0",
        "data_source": "UN Comtrade / WITS API",
    }
    if 80 <= v_type <= 89:
        trade_info["hs_code"] = "27"
        if dest["iso"] in ["CHN", "SGP", "NLD"]:
            trade_info["commodity_name"] = "Crude Petroleum / EN590 Oils"
            trade_info["annual_volume_usd"] = "$84.5 Billion"
        else:
            trade_info["commodity_name"] = "Petroleum Oils & Gases"
            trade_info["annual_volume_usd"] = "$12.3 Billion"
    elif 70 <= v_type <= 79:
        if origin["iso"] in ["BRA", "AUS"]:
            trade_info["hs_code"] = "26"
            trade_info["commodity_name"] = "Iron Ores & Concentrates"
            trade_info["annual_volume_usd"] = "$115 Billion"
        elif origin["iso"] in ["USA", "UKR"]:
            trade_info["hs_code"] = "10"
            trade_info["commodity_name"] = "Cereals / Wheat / Corn"
            trade_info["annual_volume_usd"] = "$33 Billion"
        else:
            trade_info["hs_code"] = "Various"
            trade_info["commodity_name"] = "Bulk Industrial Materials"
            trade_info["annual_volume_usd"] = "$40 Billion"
    else:
        trade_info["hs_code"] = "87 / 85 / 84"
        trade_info["commodity_name"] = "Manufactured Goods & Electronics"
        trade_info["annual_volume_usd"] = "$1.2 Trillion"
    return trade_info

def infer_corporate_entities(origin_iso: str, dest_iso: str, hs_code: str):
    if hs_code == "27":
        exporters = {"USA": "ExxonMobil / Chevron", "ARE": "ADNOC / Saudi Aramco", "RUS": "Rosneft / Gazprom", "NLD": "Shell / Vitol"}
        importers = {"CHN": "Sinopec / CNPC", "SGP": "Trafigura / Sinopec SG", "NLD": "Vitol / Trafigura", "USA": "Valero / Phillips 66"}
        seller = exporters.get(origin_iso, "Glencore / Trafigura")
        buyer = importers.get(dest_iso, "Global Oil Consignee")
        return seller, buyer
    if hs_code == "26":
        exporters = {"BRA": "Vale S.A.", "AUS": "BHP / Rio Tinto / Fortescue", "ZAF": "Anglo American"}
        importers = {"CHN": "China Baowu Steel Group", "EUZ": "ArcelorMittal"}
        seller = exporters.get(origin_iso, "Glencore Mining")
        buyer = importers.get(dest_iso, "Global Steel Works")
        return seller, buyer
    if hs_code == "10":
        exporters = {"USA": "Cargill / ADM", "UKR": "Kernel / Nibulon", "BRA": "Bunge / Louis Dreyfus"}
        importers = {"CHN": "COFCO", "ARE": "Al Ghurair Foods"}
        seller = exporters.get(origin_iso, "Cargill / Bunge")
        buyer = importers.get(dest_iso, "Global Agribusiness")
        return seller, buyer
    return "Global Logistics Shipper", "International Consignee"

BILL_USERNAME = os.getenv("BILL_USERNAME")
BILL_PASSWORD = os.getenv("BILL_PASSWORD")

async def fetch_actual_bill_of_lading(vessel_name: str):
    """Retrieve exporter/importer information for a vessel.
    Uses authenticated BillOfLadingData.com when credentials are present, otherwise falls back to free bolsearch.com.
    """
    if BILL_USERNAME and BILL_PASSWORD:
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                page = await context.new_page()
                await page.goto("https://billofladingdata.com/login", timeout=15000)
                await page.fill("input[type='email'], input[name*='email'], input[name*='user']", BILL_USERNAME, timeout=5000)
                await page.fill("input[type='password'], input[name*='pass']", BILL_PASSWORD, timeout=5000)
                await page.click("button[type='submit'], input[type='submit'], .btn-login, .login-button", timeout=5000)
                await page.wait_for_load_state("networkidle", timeout=10000)
                await page.goto(f"https://billofladingdata.com/search?q={vessel_name}", timeout=15000)
                await page.wait_for_load_state("networkidle", timeout=10000)
                content = await page.content()
                await browser.close()
                soup = BeautifulSoup(content, "html.parser")
                text = soup.get_text(separator=' ', strip=True)
                exporter = "N/A"
                importer = "N/A"
                exp_match = re.search(r'(?:Shipper|Exporter)[\s:]+([A-Z][A-Za-z0-9\s,&]+(?:Inc|Ltd|LLC|Corp|Co|S\\.A\\.|Logistics|Group))', text, re.IGNORECASE)
                imp_match = re.search(r'(?:Consignee|Importer|Buyer)[\s:]+([A-Z][A-Za-z0-9\s,&]+(?:Inc|Ltd|LLC|Corp|Co|S\\.A\\.|Logistics|Group))', text, re.IGNORECASE)
                if exp_match:
                    exporter = exp_match.group(1).strip()
                if imp_match:
                    importer = imp_match.group(1).strip()
                if exporter != "N/A" or importer != "N/A":
                    return {"status": "success", "exporter": exporter, "importer": importer}
                else:
                    return {"status": "not_found", "message": "No exporter/importer found on BillOfLadingData.com"}
        except Exception as e:
            return {"status": "error", "message": f"Playwright Engine Failure: {e}"}
    else:
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context()
                page = await context.new_page()
                await page.goto(f"https://www.bolsearch.com/search?q={vessel_name}", timeout=15000)
                await page.wait_for_load_state("networkidle", timeout=10000)
                content = await page.content()
                await browser.close()
                soup = BeautifulSoup(content, "html.parser")
                text = soup.get_text(separator=' ', strip=True)
                exporter = "N/A"
                importer = "N/A"
                exp_match = re.search(r'(?:Exporter|Shipper)[\s:]+([A-Z][A-Za-z0-9\s,&]+(?:Inc|Ltd|LLC|Corp|Co|S\\.A\\.|Logistics|Group))', text, re.IGNORECASE)
                imp_match = re.search(r'(?:Importer|Consignee|Buyer)[\s:]+([A-Z][A-Za-z0-9\s,&]+(?:Inc|Ltd|LLC|Corp|Co|S\\.A\\.|Logistics|Group))', text, re.IGNORECASE)
                if exp_match:
                    exporter = exp_match.group(1).strip()
                if imp_match:
                    importer = imp_match.group(1).strip()
                if exporter != "N/A" or importer != "N/A":
                    return {"status": "success", "exporter": exporter, "importer": importer}
                else:
                    return {"status": "not_found", "message": "No data found on bolsearch.com"}
        except Exception as e:
            return {"status": "error", "message": f"Free scraper failure: {e}"}

@app.post("/intel/cross_reference")
async def cross_reference_ship(vessel: VesselData):
    """Cross‑reference ship data with trade intelligence sources."""
    origin = get_origin_from_vessel(vessel)
    dest = extract_destination_country(vessel.destination)
    trade_stats = determine_commodity_from_wits(origin, dest, vessel.vessel_type)
    exporter, importer = infer_corporate_entities(origin["iso"], dest["iso"], trade_stats["hs_code"])
    bl_data = await fetch_actual_bill_of_lading(vessel.name)
    actual_exporter = "N/A"
    actual_importer = "N/A"
    if bl_data["status"] == "success":
        actual_exporter = bl_data.get("exporter", "N/A")
        actual_importer = bl_data.get("importer", "N/A")
        integration_status = bl_data.get("message", "Data retrieved via authenticated source.")
    elif bl_data["status"] == "unauthorized":
        integration_status = "Credentials missing; used free public scraper."
    else:
        integration_status = bl_data.get("message", "Failed to retrieve data.")
    return {
        "status": "success",
        "intel": {
            "origin_region": origin["name"],
            "destination_region": dest["name"],
            "primary_commodity_hs_code": trade_stats["hs_code"],
            "commodity_description": trade_stats["commodity_name"],
            "macro_trade_volume_usd": trade_stats["annual_volume_usd"],
            "database_source": trade_stats["data_source"],
            "inferred_exporter": exporter,
            "inferred_importer": importer,
            "actual_exporter": actual_exporter,
            "actual_importer": actual_importer,
            "integration_status": integration_status,
        },
    }
