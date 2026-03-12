from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import json
import os

app = FastAPI(title="LuxEstate API", version="1.0.0")

# ─── MODELS ───────────────────────────────────────────────────────────────────

class Property(BaseModel):
    id: int
    title: str
    type: str          # sale | rent
    category: str      # apartment | villa | office | land
    price: float
    location: str
    city: str
    bedrooms: int
    bathrooms: int
    area: float        # sq ft
    image: str
    badge: Optional[str] = None   # "New" | "Hot" | "Reduced"
    description: str
    amenities: List[str]
    year_built: int
    parking: bool
    furnished: bool

class ContactForm(BaseModel):
    name: str
    email: str
    phone: str
    message: str
    property_id: Optional[int] = None

# ─── MOCK DATABASE ─────────────────────────────────────────────────────────────

PROPERTIES = [
    Property(id=1, title="Skyline Penthouse", type="sale", category="apartment",
        price=2850000, location="Marina District", city="San Francisco",
        bedrooms=4, bathrooms=3, area=3200,
        image="https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=800&q=80",
        badge="Hot", description="Stunning penthouse with panoramic bay views, chef's kitchen, and private rooftop terrace. Floor-to-ceiling windows throughout.",
        amenities=["Pool","Gym","Concierge","Valet","Smart Home","Wine Cellar"],
        year_built=2019, parking=True, furnished=True),

    Property(id=2, title="Garden Villa Retreat", type="sale", category="villa",
        price=1450000, location="Hillside Estates", city="Beverly Hills",
        bedrooms=5, bathrooms=4, area=4800,
        image="https://images.unsplash.com/photo-1580587771525-78b9dba3b914?w=800&q=80",
        badge="New", description="Elegant Mediterranean villa surrounded by lush gardens. Infinity pool, outdoor kitchen, and home theater.",
        amenities=["Pool","Garden","Home Theater","Gym","BBQ","Smart Home"],
        year_built=2021, parking=True, furnished=False),

    Property(id=3, title="Downtown Loft Studio", type="rent", category="apartment",
        price=4200, location="SoHo District", city="New York",
        bedrooms=1, bathrooms=1, area=980,
        image="https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800&q=80",
        badge=None, description="Industrial-chic loft with exposed brick, polished concrete floors, and designer fixtures. Steps from top restaurants.",
        amenities=["Doorman","Rooftop","Gym","Storage","Bike Room"],
        year_built=2015, parking=False, furnished=True),

    Property(id=4, title="Coastal Dream House", type="sale", category="villa",
        price=3200000, location="Malibu Beach", city="Malibu",
        bedrooms=6, bathrooms=5, area=5600,
        image="https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=800&q=80",
        badge="Hot", description="Breathtaking beachfront property with direct ocean access. Private dock, infinity pool, and stunning sunset views.",
        amenities=["Private Beach","Pool","Dock","Gym","Smart Home","Cinema"],
        year_built=2020, parking=True, furnished=True),

    Property(id=5, title="Midtown Executive Office", type="rent", category="office",
        price=12500, location="Midtown Manhattan", city="New York",
        bedrooms=0, bathrooms=2, area=2400,
        image="https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
        badge=None, description="Premium Class-A office space with stunning city views. Fully fitted boardroom, reception, and collaborative spaces.",
        amenities=["24/7 Access","Concierge","Meeting Rooms","Parking","Fiber Internet"],
        year_built=2018, parking=True, furnished=True),

    Property(id=6, title="Modern City Apartment", type="rent", category="apartment",
        price=3100, location="Lincoln Park", city="Chicago",
        bedrooms=2, bathrooms=2, area=1350,
        image="https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800&q=80",
        badge="Reduced", description="Beautifully renovated apartment with open-plan living, gourmet kitchen, and private balcony overlooking the park.",
        amenities=["Doorman","Pool","Gym","Rooftop","Parking","Pet Friendly"],
        year_built=2017, parking=True, furnished=False),

    Property(id=7, title="Heritage Brownstone", type="sale", category="apartment",
        price=1780000, location="Brooklyn Heights", city="New York",
        bedrooms=3, bathrooms=2, area=2100,
        image="https://images.unsplash.com/photo-1449844908441-8829872d2607?w=800&q=80",
        badge="New", description="Fully restored 1890s brownstone blending historic charm with modern amenities. Original details preserved throughout.",
        amenities=["Garden","Fireplace","Wine Cellar","Smart Home","Storage"],
        year_built=1890, parking=False, furnished=False),

    Property(id=8, title="Desert Oasis Villa", type="sale", category="villa",
        price=890000, location="Scottsdale North", city="Scottsdale",
        bedrooms=4, bathrooms=3, area=3800,
        image="https://images.unsplash.com/photo-1571055107559-3e67626fa8be?w=800&q=80",
        badge=None, description="Contemporary desert architecture with dramatic mountain views. Resort-style pool, outdoor living spaces, and solar energy.",
        amenities=["Pool","Spa","Mountain Views","Solar","Smart Home","Golf Access"],
        year_built=2022, parking=True, furnished=False),
]

# ─── API ROUTES ────────────────────────────────────────────────────────────────

@app.get("/api/properties", response_model=List[Property])
def get_properties(
    type: Optional[str] = None,
    category: Optional[str] = None,
    city: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_beds: Optional[int] = None,
):
    results = PROPERTIES
    if type:        results = [p for p in results if p.type == type]
    if category:    results = [p for p in results if p.category == category]
    if city:        results = [p for p in results if city.lower() in p.city.lower()]
    if min_price:   results = [p for p in results if p.price >= min_price]
    if max_price:   results = [p for p in results if p.price <= max_price]
    if min_beds:    results = [p for p in results if p.bedrooms >= min_beds]
    return results

@app.get("/api/properties/{property_id}", response_model=Property)
def get_property(property_id: int):
    for p in PROPERTIES:
        if p.id == property_id:
            return p
    raise HTTPException(status_code=404, detail="Property not found")

@app.get("/api/stats")
def get_stats():
    return {
        "total_properties": len(PROPERTIES),
        "for_sale": len([p for p in PROPERTIES if p.type == "sale"]),
        "for_rent": len([p for p in PROPERTIES if p.type == "rent"]),
        "cities": list(set(p.city for p in PROPERTIES)),
        "avg_price_sale": round(sum(p.price for p in PROPERTIES if p.type == "sale") / max(1, len([p for p in PROPERTIES if p.type == "sale"])), 0),
    }

@app.post("/api/contact")
def submit_contact(form: ContactForm):
    # In production: save to DB, send email, etc.
    return {"success": True, "message": f"Thank you {form.name}! We'll contact you within 24 hours."}

@app.get("/api/featured", response_model=List[Property])
def get_featured():
    return [p for p in PROPERTIES if p.badge in ["Hot", "New"]][:3]

# ─── SERVE FRONTEND ────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")
