
# Made-in-China Scraper

## Overview
This scraper extracts product and supplier data from [Made-in-China.com](https://www.made-in-china.com). It performs the following tasks:

1. Collects all category links.
2. Extracts subcategory links from the "More" section of each category.
3. Visits each subcategory link to gather product listings (with pagination support).
4. Scrapes individual product pages for product and supplier details.
5. Inserts the extracted data into a PostgreSQL database.

---

## Database Tables

### 🗂 Products Table

```sql
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    main_category TEXT,
    sub_category TEXT,
    product_type TEXT,
    product_name TEXT,
    cas_no TEXT,
    model_no TEXT,
    price_tiers TEXT,
    customization TEXT,
    production_capacity TEXT,
    url TEXT,
    company_name TEXT,
    description TEXT
);
```

### 🏢 Suppliers Table

```sql
CREATE TABLE IF NOT EXISTS suppliers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(255),
    company_address TEXT,
    company_info TEXT,
    main_products TEXT,
    address TEXT,
    main_markets TEXT,
    incoterms VARCHAR(100),
    payment_terms VARCHAR(100),
    average_lead_time VARCHAR(100),
    contact_link TEXT
);
```

---

## Notes
- Ensure your PostgreSQL database is set up and credentials are properly configured in your script.
- Make sure to handle pagination and timeouts to avoid IP blocking.
