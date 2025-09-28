import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time,re

def format_price(raw):
    raw = raw.strip()
    if "Negotiable" in raw or "negotiable" in raw:
        return "Negotiable"
    price_match = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", raw)
    if price_match:
        return " - ".join(p.replace(",", "") for p in price_match) + " USD"
    return raw

def extract_price():
    prices = []

    # ✅ Format 1: Tiered prices
    tiered_price_blocks = driver.find_elements(By.CSS_SELECTOR, ".swiper-slide-div")
    if tiered_price_blocks:
        for block in tiered_price_blocks:
            try:
                amount = block.find_element(By.CLASS_NAME, "swiper-money-container").text.strip()
                unit = block.find_element(By.CLASS_NAME, "swiper-unit-container").text.strip()
                prices.append(f"{format_price(amount)} - {unit}")
            except:
                continue

    # ✅ Format 2: Price Range
    try:
        range_price = driver.find_element(By.CLASS_NAME, "only-one-priceNum-td-left").text.strip()
        moq = driver.find_element(By.CLASS_NAME, "only-one-priceNum-price").text.strip()
        prices.append(f"{format_price(range_price)} - {moq}")
    except:
        pass

    # ✅ Format 3: Negotiable
    try:
        negotiable_price = driver.find_element(By.CLASS_NAME, "no-price-color").text.strip()
        negotiable_moq = driver.find_element(By.CLASS_NAME, "mini-font-size").text.strip()
        prices.append(f"{format_price(negotiable_price)} - {negotiable_moq}")
    except:
        pass

    return " | ".join(prices) if prices else "Price not found"

# Setup undetected Chrome
options = uc.ChromeOptions()
options.add_argument("--start-maximized")

driver = uc.Chrome(options=options)
driver.get("https://m.made-in-china.com/catlist")

time.sleep(3)  # Wait for main page to load

# Step 1: Find all <a class="sub-item"> with "More"
more_links_elements = driver.find_elements(
    By.XPATH,
    "//a[contains(@class, 'sub-item') and contains(translate(normalize-space(string()), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'more')]"
)

# Step 2: Normalize & build full URLs
more_links = []
for elem in more_links_elements:
    href = elem.get_attribute("href")
    if href:
        if href.startswith("/"):
            href = "https://m.made-in-china.com" + href
        more_links.append(href)

print(f"🔗 Found {len(more_links)} 'More' links.")

# Step 3: Collect <a href> tags ONLY inside <div class="catelog-list">
collected_sub_links = []

for i, url in enumerate(more_links):
    if i > 1:
        break
    try:
        print(f"\n📂 Opening: {url}")
        driver.get(url)
        time.sleep(2)

        # Wait and find the container
        container = driver.find_element(By.CLASS_NAME, "catelog-list")

        # Now collect <a> tags only inside this container
        a_tags = container.find_elements(By.TAG_NAME, "a")
        for tag in a_tags:
            collected_sub_links.append(tag.get_attribute("href"))

    except Exception as e:
        print(f"❌ Failed to process: {url}\n   Error: {e}")
    
print(f"\n📦 Total sub-links found inside all '.catelog-list' divs: {len(collected_sub_links)}")

collected_sub_links = collected_sub_links[:2]
product_links = []

for sub_url in collected_sub_links:
    page_count = 0
    try:
        driver.get(sub_url)
        time.sleep(2)
        while page_count < 1:
            print(f"📄 Visiting: {driver.current_url}")
            time.sleep(2)

            # Extract product links from .product-wrap
            product_wraps = driver.find_elements(By.CLASS_NAME, "product-wrap")
            for wrap in product_wraps:
                try:
                    a_tag = wrap.find_element(By.CSS_SELECTOR, "h2.product-name > a")
                    href = a_tag.get_attribute("href")
                    if href and href.startswith("http"):
                        product_links.append(href)
                except:
                    continue

            # Locate the pager and get the <a> after <strong>
            try:
                pager = driver.find_element(By.CLASS_NAME, "pager")
                children = pager.find_elements(By.XPATH, ".//div[@class='page-num']/*")

                found_strong = False
                next_href = None

                for child in children:
                    if child.tag_name.lower() == "strong":
                        found_strong = True
                    elif found_strong and child.tag_name.lower() == "a":
                        next_href = child.get_attribute("href")
                        break

                if next_href:
                    print(f"➡️ Navigating to next page: {next_href}")
                    driver.get(next_href)
                    page_count += 1
                    time.sleep(2)
                else:
                    print("✅ No next page found. Done with this subcategory.")
                    break

            except Exception as e:
                print(f"🚫 Pagination error: {e}")
                break

    except Exception as e:
        print(f"❌ Error visiting subcategory {sub_url}: {e}")

# Remove duplicates
product_links = list(set(product_links))

# Final results
print(f"\n✅ Done. Collected {len(product_links)} product links.\n")

product_links = product_links[:2]


for link in product_links:
    try:
        driver.get(link)
        time.sleep(2)
        
        # Category
        try:
            category_links = driver.find_elements(By.CSS_SELECTOR, ".sr-QPWords-item a")
            categories = [link.text.strip() for link in category_links]
            main_category = categories[1] if len(categories) > 1 else ""
            sub_category = categories[2] if len(categories) > 2 else ""
            product_type = categories[3] if len(categories) > 3 else ""
        except:
            main_category = ""
            sub_category = ""
            product_type = ""

        # Product Name
        try:
            name_elem = driver.find_element(By.CSS_SELECTOR, "h1.sr-proMainInfo-baseInfoH1")
            product_name = name_elem.text.strip()
        except NoSuchElementException:
            product_name = ""

        # CAS No.
        try:
            cas_no = driver.find_element(By.XPATH, "//th[text()='CAS No.:']/following-sibling::td").text.strip()
        except:
            cas_no = ""
            
        # Model No.
        try:
            model_no = driver.find_element(By.XPATH, "//div[contains(text(), 'Model NO.')]/following-sibling::div").text.strip()
        except:
            model_no = ""
            
        # Price Tiers
        final_prices = extract_price()
        

        # Customization
        try:
            customization = driver.find_element(By.XPATH, "//th[text()='Customization:']/following-sibling::td").text.strip()
        except:
            customization = ""

        # Production Capacity
        try:
            production_capacity = driver.find_element(By.XPATH, "//div[contains(text(), 'Production Capacity')]/following-sibling::div").text.strip()
        except:
            production_capacity = ""
        driver.find_element(By.XPATH, "//a[contains(., 'Product Description')]").click()
        time.sleep(1)  # Let content load
        
        # Contact Link
        try:
            contact_link = driver.find_element(By.CSS_SELECTOR, "a.button-link-contact").get_attribute("href")
        except:
            contact_link = ""

        # Company Name
        try:
            company_name = driver.find_element(By.CSS_SELECTOR, ".sr-comInfo-title .title-txt span").text.strip()
        except:
            company_name = ""
    

        # Product Description
        try:
            desc = driver.find_element(By.CSS_SELECTOR, "div.sr-layout-content.detail-desc").text.strip()
        except:
            desc = ""
            print("Product Description not found.")

        # Company Info 
        driver.find_element(By.XPATH, "//a[contains(., 'Company Info')]").click()
        driver.execute_script("window.scrollBy(0, 500);")  # scrolls down 1000 pixels
        time.sleep(5)   # Let lazy content load
        
        # Correct selector for company profile block
        try:
            company = driver.find_element(By.CSS_SELECTOR, ".sr-layout-block.J-block.sr-comProfile").text.strip()
        except:
            company = ""
            
        # Company Address   
        address = ""

        try:
            # Locate the company profile table
            table = driver.find_element(By.CSS_SELECTOR, "div.sr-comProfile-infos.infos-top table")

            # Loop through each row
            rows = table.find_elements(By.TAG_NAME, "tr")
            for row in rows:
                tds = row.find_elements(By.TAG_NAME, "td")
                if len(tds) >= 3:
                    label = tds[1].text.strip().lower()
                    if "address" in label:
                        address = tds[2].text.strip()
                        break

        except Exception as e:
            pass


        # 📌 Display collected info
        print("\n📌 Product Details:")
        print(f"Main Category: {main_category}")
        print(f"Sub Category: {sub_category}")
        print(f"Product type: {product_type}")
        print(f"Name: {product_name}")
        print(f"CAS No.: {cas_no}")
        print(f"Model No.: {model_no}")
        print(f"Price Tiers: {final_prices}")
        print(f"Customization: {customization}")
        print(f"Production Capacity: {production_capacity}")
        print(f"URL: {link}")
        print(f"Contact Link: {contact_link}")
        print(f"Company Name: {company_name}")
        print("Address:", address)
        print(f"Company Info:\n{company[:300]}...")         # Limit to first 300 chars
        print(f"Description:\n{desc[:300]}...")  # Limit to first 300 chars for readability
        print("-" * 60)

    except Exception as e:
        print(f"❌ Failed to process product: {link}\n   Error: {e}")
