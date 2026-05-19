import json
import random

formula_categories = {
    "Paracetamol 500mg": "Pain Relief", 
    "Paracetamol 650mg": "Pain Relief", 
    "Ibuprofen 400mg": "Pain Relief",
    "Diclofenac 50mg": "Pain Relief", 
    "Aceclofenac 100mg": "Pain Relief", 
    "Tramadol 50mg": "Pain Relief",
    "Amoxicillin 500mg": "Antibiotics", 
    "Azithromycin 500mg": "Antibiotics",
    "Pantoprazole 40mg": "Antacids", 
    "Rabeprazole 20mg": "Antacids", 
    "Omeprazole 20mg": "Antacids",
    "Cetirizine 10mg": "Allergy", 
    "Levocetirizine 5mg": "Allergy",
    "Metformin 500mg": "Diabetes", 
    "Metformin 1000mg": "Diabetes", 
    "Glimepiride 1mg": "Diabetes", 
    "Glimepiride 2mg": "Diabetes",
    "Telmisartan 40mg": "Cardiac", 
    "Telmisartan 80mg": "Cardiac",
    "Amlodipine 5mg": "Cardiac", 
    "Atorvastatin 10mg": "Cardiac", 
    "Atorvastatin 20mg": "Cardiac", 
    "Rosuvastatin 10mg": "Cardiac",
    "Aspirin 75mg": "Cardiac", 
    "Aspirin 150mg": "Cardiac", 
    "Clopidogrel 75mg": "Cardiac",
    "Vitamin C 500mg": "Vitamins", 
    "Vitamin D3 60000 IU": "Vitamins", 
    "Calcium 500mg + Vitamin D3 250 IU": "Vitamins", 
    "Multivitamin": "Vitamins"
}

brands = {
    "Paracetamol 500mg": ["Crocin", "Calpol", "Dolo", "Pacimol", "Tylenol"],
    "Paracetamol 650mg": ["Dolo 650", "Crocin 650", "Calpol 650", "P 650", "Macfast 650"],
    "Ibuprofen 400mg": ["Brufen 400", "Ibugesic 400", "Combiflam", "Flexon", "Advil"],
    "Amoxicillin 500mg": ["Mox 500", "Novamox 500", "Amoxil", "Wymox", "Trimox"],
    "Azithromycin 500mg": ["Azee 500", "Azithral 500", "Zithromax", "Zathrin", "Azax 500"],
    "Pantoprazole 40mg": ["Pan 40", "Pantocid 40", "Pantodac 40", "Protera 40", "Pentab 40"],
    "Rabeprazole 20mg": ["Razo 20", "Veloz 20", "Rabium 20", "Cyra 20", "Rablet 20"],
    "Omeprazole 20mg": ["Omez 20", "Ocid 20", "Omee", "Omesec", "Prilosec"],
    "Cetirizine 10mg": ["Cetzine", "Okacet", "Alerid", "Zyrtec", "Cetcip"],
    "Levocetirizine 5mg": ["1-AL", "Levocet", "L-Cetzine", "Xyzal", "Teczine"],
    "Metformin 500mg": ["Glycomet 500", "Gluconorm 500", "Riomet", "Okamet", "Metmac"],
    "Metformin 1000mg": ["Glycomet 1000", "Gluconorm 1000", "Zomet 1000", "Cetapin", "Metgem"],
    "Glimepiride 1mg": ["Amaryl 1m", "Glimy 1", "Zoryl 1", "Euglim 1", "Iglim 1"],
    "Glimepiride 2mg": ["Amaryl 2m", "Glimy 2", "Zoryl 2", "Euglim 2", "Iglim 2"],
    "Telmisartan 40mg": ["Telma 40", "Tazloc 40", "Telmikind 40", "Sartel 40", "Telvas 40"],
    "Telmisartan 80mg": ["Telma 80", "Tazloc 80", "Telmikind 80", "Sartel 80", "Telvas 80"],
    "Amlodipine 5mg": ["Amlokind 5", "Amlong 5", "Amlovas 5", "Stamlo 5", "Amdepin 5"],
    "Atorvastatin 10mg": ["Atorva 10", "Lipikind 10", "Lipitor 10", "Storvas 10", "Astin 10"],
    "Atorvastatin 20mg": ["Atorva 20", "Lipikind 20", "Lipitor 20", "Storvas 20", "Astin 20"],
    "Rosuvastatin 10mg": ["Rozavel 10", "Rosuvas 10", "Creastor 10", "Novastat 10", "Zyrova 10"],
    "Aspirin 75mg": ["Ecosprin 75", "Disprin 75", "Asprin 75", "Delisprin 75", "Loprin 75"],
    "Aspirin 150mg": ["Ecosprin 150", "Disprin 150", "Asprin 150", "Delisprin 150", "Loprin 150"],
    "Clopidogrel 75mg": ["Clavix 75", "Plavix 75", "Deplatt 75", "Clopilet 75", "Stromix 75"],
    "Vitamin C 500mg": ["Limcee", "Celin", "Chewcee", "Sukcee", "Ascorbex"],
    "Vitamin D3 60000 IU": ["Uprise-D3", "Calcirol", "D3 Must", "Lumia 60k", "Arachitol"],
    "Calcium 500mg + Vitamin D3 250 IU": ["Shelcal 500", "Gemcal", "Osteocem", "Cipcal", "Calcimax"],
    "Multivitamin": ["Zincovit", "Supradyn", "A to Z NS", "Becosules", "Maxirich"],
    "Diclofenac 50mg": ["Voveran 50", "Reactin 50", "Dicloran 50", "Nac 50", "Defnac 50"],
    "Aceclofenac 100mg": ["Zerodol", "Hifenac", "Aclo 100", "Afenac", "Dolokind"],
    "Tramadol 50mg": ["Tramazac 50", "Contramal 50", "Ultram", "Supradol 50", "Domadol 50"]
}

base_prices = {
    "Paracetamol 500mg": 15.0, "Paracetamol 650mg": 30.0, "Ibuprofen 400mg": 18.0,
    "Amoxicillin 500mg": 85.0, "Azithromycin 500mg": 120.0, "Pantoprazole 40mg": 140.0,
    "Rabeprazole 20mg": 95.0, "Omeprazole 20mg": 55.0, "Cetirizine 10mg": 18.0,
    "Levocetirizine 5mg": 45.0, "Metformin 500mg": 25.0, "Metformin 1000mg": 40.0,
    "Glimepiride 1mg": 35.0, "Glimepiride 2mg": 55.0, "Telmisartan 40mg": 75.0,
    "Telmisartan 80mg": 130.0, "Amlodipine 5mg": 20.0, "Atorvastatin 10mg": 60.0,
    "Atorvastatin 20mg": 110.0, "Rosuvastatin 10mg": 145.0, "Aspirin 75mg": 5.0,
    "Aspirin 150mg": 8.0, "Clopidogrel 75mg": 90.0, "Vitamin C 500mg": 22.0,
    "Vitamin D3 60000 IU": 250.0, "Calcium 500mg + Vitamin D3 250 IU": 115.0,
    "Multivitamin": 105.0, "Diclofenac 50mg": 45.0, "Aceclofenac 100mg": 55.0,
    "Tramadol 50mg": 85.0
}

medicines = []
for f, cat in formula_categories.items():
    for b in brands[f]:
        base = base_prices[f]
        p_1mg = round(base * random.uniform(0.95, 1.15), 2)
        p_apollo = round(base * random.uniform(0.98, 1.20), 2)
        p_pharmeasy = round(base * random.uniform(0.90, 1.10), 2)
        p_davaindia = round(base * random.uniform(0.60, 0.85), 2) 
        
        medicines.append({
            "formula_name": f,
            "brand_title": b,
            "category": cat,
            "price_1mg": p_1mg,
            "price_apollo": p_apollo,
            "price_pharmeasy": p_pharmeasy,
            "price_davaindia": p_davaindia
        })

with open('c:/Games/med/MediBay/api/medicines.json', 'w') as f:
    json.dump(medicines, f, indent=4)
