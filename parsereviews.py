from bs4 import BeautifulSoup
import json
import re

with open("listing_fr.html", "r", encoding="utf-8") as file:
    html = file.read()

soup = BeautifulSoup(html, "lxml")

def safe_select_text(selector, base=soup):
    element = base.select_one(selector)
    return element.get_text(strip=True) if element else "N/A"

def split_field1(text):
    if text == "N/A":
        return "N/A", "N/A", "N/A"
    cleaned = re.sub(r'(\d)', r' \1', text).strip()
    parts = cleaned.split()
    idx = next((i for i, p in enumerate(parts) if p.isdigit()), None)
    if idx is not None:
        before_num = " ".join(parts[:idx]).strip()
        field1c = " ".join(parts[idx:]).strip()
        if "," in before_num:
            name_part, loc_part = before_num.split(",", 1)
            return name_part.strip(), loc_part.strip(), field1c
        else:
            chunks = before_num.split(maxsplit=1)
            name = chunks[0].strip() if chunks else "N/A"
            loc = chunks[1].strip() if len(chunks) > 1 else "N/A"
            return name, loc, field1c
    else:
        return text, "N/A", "N/A"

business_name = safe_select_text("h1")
business_field1 = safe_select_text("div.y-css-9vtc3g")
business_field2 = safe_select_text("div.y-css-1pna1xe")
business_location = safe_select_text("address")

field1a, field1b, field1c = split_field1(business_field1)

reviews = []
review_blocks = soup.select("div.review__373c0__13kpL")

for r in review_blocks[:5]:
    reviewer_block = safe_select_text("div.y-css-9vtc3g", base=r)
    r_name, r_location, r_review_count = split_field1(reviewer_block)
    rating = r.select_one("div.i-stars")
    date = r.select_one("span.css-chan6m")
    text = r.select_one("p.comment__373c0__Nsutg")
    review_data = {
        "reviewer_name": r_name,
        "reviewer_location": r_location,
        "reviewer_review_count": r_review_count,
        "rating": rating["aria-label"].split()[0] if rating and rating.has_attr("aria-label") else "N/A",
        "date": date.get_text(strip=True) if date else "N/A",
        "text": text.get_text(strip=True) if text else "N/A"
    }
    reviews.append(review_data)

parsed_data = {
    "business": {
        "Business name": business_name,
        "Name": field1a,
        "Address of the reviewer": field1b,
        "Number of reviews": field1c,
        "location": business_location
    },
    "reviews": reviews
}

with open("parsed_reviews.json", "w", encoding="utf-8") as f:
    json.dump(parsed_data, f, indent=4, ensure_ascii=False)

print("Parsed data saved to parsed_reviews.json")


