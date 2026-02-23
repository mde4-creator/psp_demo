import random
import numpy as np
import pandas as pd


def choice_weighted(options):
    values, weights = zip(*options)
    return random.choices(values, weights=weights, k=1)[0]


def make_asset_id(i: int) -> str:
    return f"A{i:03d}"


def safe_note():
    return random.choice([
        "Includes digital inventory",
        "Broadcast heavy exposure",
        "Strong local engagement",
        "Category exclusivity included",
        "Hospitality focused package",
        "Digital first activation",
        "High visibility placement",
        "Short term test deal",
        "Multi asset bundle",
    ])


def generate(n=500, seed=7):
    random.seed(seed)
    np.random.seed(seed)

    leagues = [
        ("NFL", 0.16), ("NBA", 0.14), ("MLB", 0.12), ("NHL", 0.10),
        ("MLS", 0.10), ("NCAA", 0.20), ("WNBA", 0.06),
        ("NWSL", 0.06), ("F1", 0.03), ("PGA", 0.03),
    ]

    asset_types = [
        ("Jersey Patch", 0.14), ("Presenting Sponsor", 0.16),
        ("LED Signage", 0.12), ("In-Arena Signage", 0.10),
        ("Naming Rights", 0.05), ("Social Series", 0.16),
        ("Official Partner Designation", 0.10),
        ("Category Exclusivity Package", 0.05),
        ("Hospitality Package", 0.06), ("Content Series", 0.06),
    ]

    market_tiers = [("Small", 0.45), ("Medium", 0.35), ("Large", 0.20)]

    markets = [
        ("New York","NY","Large"),("Los Angeles","CA","Large"),
        ("Chicago","IL","Large"),("Dallas","TX","Large"),
        ("Miami","FL","Large"),("Boston","MA","Large"),
        ("Philadelphia","PA","Large"),("San Francisco","CA","Large"),

        ("Denver","CO","Medium"),("Seattle","WA","Medium"),
        ("Minneapolis","MN","Medium"),("Phoenix","AZ","Medium"),
        ("Atlanta","GA","Medium"),("Detroit","MI","Medium"),
        ("Charlotte","NC","Medium"),("Nashville","TN","Medium"),
        ("Austin","TX","Medium"),("San Diego","CA","Medium"),

        ("Omaha","NE","Small"),("Tulsa","OK","Small"),
        ("Birmingham","AL","Small"),("Boise","ID","Small"),
        ("Reno","NV","Small"),("Madison","WI","Small"),
        ("Spokane","WA","Small"),("Des Moines","IA","Small"),
        ("Charleston","SC","Small"),("Providence","RI","Small"),
    ]

    categories = [
        "Financial Services","Insurance","Automotive","Consumer Tech",
        "Telecom","Beverage","Beer","Healthcare","Airline",
        "Retail","Streaming","QSR","Sportswear","Energy Drink","Travel","CPG"
    ]

    brands = {
        "Financial Services":["Visa","Mastercard","AmEx","Chase","Capital One"],
        "Insurance":["State Farm","Allstate","GEICO","Progressive"],
        "Automotive":["Toyota","Ford","Chevrolet","Honda"],
        "Consumer Tech":["Apple","Samsung","Google","Microsoft"],
        "Telecom":["Verizon","AT&T","T-Mobile"],
        "Beverage":["Coca-Cola","Pepsi","Gatorade"],
        "Beer":["Budweiser","Coors Light","Michelob ULTRA"],
        "Healthcare":["CVS Health","Pfizer","UnitedHealthcare"],
        "Airline":["Delta","United","American Airlines"],
        "Retail":["Target","Walmart","Costco"],
        "Streaming":["Netflix","Prime Video","Disney+"],
        "QSR":["McDonalds","Taco Bell","Wendys"],
        "Sportswear":["Nike","Adidas","Under Armour"],
        "Energy Drink":["Red Bull","Monster"],
        "Travel":["Expedia","Airbnb","Marriott"],
        "CPG":["P&G","Unilever","Nestle"]
    }

    league_mult = {"NFL":4.6,"NBA":2.9,"MLB":2.4,"NHL":1.6,"MLS":1.5,
                   "NCAA":1.9,"WNBA":0.9,"NWSL":0.85,"F1":3.3,"PGA":1.3}

    market_mult = {"Small":0.75,"Medium":1.0,"Large":1.35}
    exclusivity_mult = {"None":1.0,"Partial":1.08,"Full":1.20}
    season_mult = {2022:0.94,2023:0.98,2024:1.02,2025:1.06}

    seasons = [2022,2023,2024,2025]
    mascots = ["United","Giants","Bears","Knights","Suns","Wolves","Stars","Storm","Hawks","Royals"]

    rows = []

    for i in range(1,n+1):

        league = choice_weighted(leagues)
        asset_type = choice_weighted(asset_types)
        market_tier = choice_weighted(market_tiers)

        city,state,_ = random.choice([m for m in markets if m[2]==market_tier])
        season = random.choice(seasons)

        term_years = random.choice([1,2,3,4,5]) if asset_type!="Naming Rights" else random.choice([7,8,10,12,15])
        deal_start_year = season
        deal_end_year = season+term_years-1

        exclusivity = random.choices(["None","Partial","Full"],weights=[0.45,0.25,0.30])[0]

        category = random.choice(categories)
        brand = random.choice(brands.get(category,["Acme"]))

        property_name = f"{city} {random.choice(mascots)}"

        # Impressions
        base = np.random.lognormal(3.4,0.55)
        impressions_m = base * league_mult[league] * market_mult[market_tier]
        impressions_m = round(float(np.clip(impressions_m,0.5,900)),1)

        impressions_tv_m = round(impressions_m*np.random.uniform(0.35,0.6),1)
        impressions_digital_m = round(impressions_m*np.random.uniform(0.2,0.4),1)
        impressions_invenue_m = round(impressions_m - impressions_tv_m - impressions_digital_m,1)

        reach_m = round(impressions_m*np.random.uniform(0.5,0.8),1)
        frequency = round(impressions_m/max(reach_m,0.1),2)

        tv_games = int(np.clip(np.random.normal(20,10),0,90))
        avg_viewers_m = round(float(np.clip(np.random.lognormal(1.2,0.5),0.1,25)),2)

        social_followers_m = round(float(np.clip(np.random.lognormal(0.2,0.6),0.05,25)),2)
        engagement_rate = round(float(np.clip(np.random.normal(0.018,0.007),0.003,0.06)),4)

        # Valuation
        cpm_usd = round(float(np.clip(np.random.normal(20,6),6,65)),2)
        paid_media_equiv = impressions_m*1_000_000/1000*cpm_usd
        paid_media_equiv = round(paid_media_equiv,-3)

        valuation_usd = round(paid_media_equiv*np.random.uniform(0.9,1.15)*season_mult[season],-3)

        conv = np.random.uniform(0.4,0.8)*exclusivity_mult[exclusivity]*season_mult[season]
        rights_fee = round(float(np.clip(paid_media_equiv*conv,50_000,55_000_000)),-3)

        activation_min = round(rights_fee*np.random.uniform(0.05,0.2),-3)
        in_kind_usd = round(random.choice([0,0,0,np.random.uniform(25_000,500_000)]),-3)

        total_value = round(rights_fee+activation_min+in_kind_usd,-3)

        rows.append({
            "asset_id":make_asset_id(i),
            "property":property_name,
            "league":league,
            "asset_type":asset_type,
            "market_tier":market_tier,
            "city":city,
            "state":state,
            "season":season,
            "deal_start_year":deal_start_year,
            "deal_end_year":deal_end_year,
            "term_years":term_years,
            "category":category,
            "brand":brand,
            "exclusivity_level":exclusivity,
            "impressions_m":impressions_m,
            "reach_m":reach_m,
            "frequency":frequency,
            "impressions_tv_m":impressions_tv_m,
            "impressions_digital_m":impressions_digital_m,
            "impressions_invenue_m":impressions_invenue_m,
            "tv_games":tv_games,
            "avg_viewers_m":avg_viewers_m,
            "social_followers_m":social_followers_m,
            "engagement_rate":engagement_rate,
            "cpm_usd":cpm_usd,
            "paid_media_equiv_usd":paid_media_equiv,
            "valuation_usd":valuation_usd,
            "rights_fee_usd":rights_fee,
            "activation_min_usd":activation_min,
            "in_kind_usd":in_kind_usd,
            "total_value_usd":total_value,
            "hospitality_days":int(np.clip(np.random.normal(6,4),0,25)),
            "player_appearances":int(np.clip(np.random.normal(1.2,1.2),0,6)),
            "notes":safe_note()
        })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate(n=500, seed=7)
    df.to_csv("sponsorship_assets_sample_500.csv",index=False)
    print("Created sponsorship_assets_sample_500.csv with 500 rows.")