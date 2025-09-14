import streamlit as st
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import pandas as pd
import time

st.set_page_config(page_title="Universal Web Scraper", layout="wide")

st.title("🌐 Universal Web Scraper")
st.write("Enter a website URL and CSS selectors to scrape data dynamically.")

# --- User Input ---
url = st.text_input("Website URL", placeholder="https://example.com/page")
parent_selector = st.text_input("Parent Selector", placeholder=".card, .post, .listing")
fields_input = st.text_area("Field Selectors (name: selector per line)",
                            placeholder="title: h3 a\nprice: .price\nlocation: .location")
pagination_selector = st.text_input("Pagination Selector (Optional)", placeholder=".pagination .next a")
max_pages = st.number_input("Max Pages", min_value=1, max_value=50, value=3, step=1)

if st.button("Scrape Data"):
    if not url or not parent_selector or not fields_input.strip():
        st.error("Please enter URL, Parent Selector, and Field Selectors.")
    else:
        # Parse field selectors into a dict
        field_selectors = {}
        for line in fields_input.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                field_selectors[key.strip()] = value.strip()

        if not field_selectors:
            st.error("Please provide at least one field selector.")
        else:
            scraped_data = []
            current_url = url
            page_count = 0

            st.info("Scraping started... Please wait.")
            progress_bar = st.progress(0)

            while current_url:
                page_count += 1
                progress_bar.progress(min(page_count / max_pages, 1.0))
                
                try:
                    response = requests.get(current_url, headers={"User-Agent": "Mozilla/5.0"})
                    response.raise_for_status()
                except requests.exceptions.RequestException as e:
                    st.error(f"Failed to fetch {current_url}: {e}")
                    break

                soup = BeautifulSoup(response.text, "html.parser")
                parent_items = soup.select(parent_selector)

                for item in parent_items:
                    row = {}
                    for field, selector in field_selectors.items():
                        element = item.select_one(selector)
                        row[field] = element.get_text(strip=True) if element else None
                    scraped_data.append(row)

                if page_count >= max_pages:
                    break

                if pagination_selector:
                    next_page = soup.select_one(pagination_selector)
                    if next_page and next_page.get("href"):
                        current_url = urljoin(current_url, next_page["href"])
                        time.sleep(1)
                    else:
                        break
                else:
                    break

            if scraped_data:
                df = pd.DataFrame(scraped_data)
                st.success(f"✅ Scraped {len(df)} records across {page_count} page(s).")
                st.dataframe(df, use_container_width=True)

                # CSV Download
                csv = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name="scraped_data.csv",
                    mime="text/csv",
                )
            else:
                st.warning("No data found with the given selectors.")
