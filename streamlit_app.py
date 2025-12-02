import streamlit as st
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def get_soup(url):
    res = requests.get(url, headers=HEADERS)
    res.raise_for_status()
    return BeautifulSoup(res.text, "lxml")

def scrape_product_details(product_url):
    soup = get_soup(product_url)

    product_name = soup.select_one("h1.-fs20")
    product_name = product_name.get_text(strip=True) if product_name else None

    brand = soup.select_one("div.-pvxs a._more")
    brand = brand.get_text(strip=True) if brand else None

    category = " > ".join([a.get_text(strip=True) for a in soup.select("div.brcbs a.cbs")])

    image_tag = soup.select_one("a.itm img")
    image_url = image_tag.get("data-src") or image_tag.get("src") if image_tag else None

    tag = soup.select_one("div.-df.-i-ctr.-pts a.bdg")
    tag = tag.get_text(strip=True) if tag else None

    sku = None
    for li in soup.select("li"):
        if "SKU" in li.get_text():
            sku = li.get_text(strip=True).replace("SKU:", "").strip()
            break

    seller = soup.select_one("p.-m.-pbs")
    seller = seller.get_text(strip=True) if seller else None

    return {
        "Category Path": category,
        "Product Name": product_name,
        "Brand": brand,
        "Image URL": image_url,
        "Tag": tag,
        "SKU": sku,
        "Seller Name": seller,
    }

# ---------------- STREAMLIT UI ---------------- #

st.title("Jumia Product Scraper")

url_input = st.text_input("Enter Jumia Product URL:")

if st.button("Scrape"):
    if url_input:
        try:
            data = scrape_product_details(url_input)
            st.success("Scraping successful!")
            st.json(data)
        except Exception as e:
            st.error(f"Error: {e}")
    else:
        st.warning("Please enter a URL.")
