import json
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path

# =========================================================
# CONFIG
# =========================================================

INPUT_JSON = "./allhlyarndata.json"

BASE_URL = "https://www.hobbylobby.com"

# =========================================================
# HELPERS
# =========================================================

def clean_html(html):

    if not html:
        return ""

    soup = BeautifulSoup(html, "html.parser")

    return soup.get_text(" ", strip=True)


def parse_details(details_html):
    """
    Parses the weird Hobby Lobby details HTML into clean fields
    """

    parsed = {
        "content": "",
        "color_description": "",
        "color_code": "",
        "yarn_weight_details": "",
        "knitting_needles": "",
        "knit_gauge": "",
        "crochet_hook": "",
        "crochet_gauge": "",
        "skein_weight": "",
        "skein_yardage": "",
        "quantity": "",
        "care_instructions": ""
    }

    if not details_html:
        return parsed

    soup = BeautifulSoup(details_html, "html.parser")

    care_mode = False
    care_lines = []

    # First parse all the labeled detail lines.
    for li in soup.find_all("li"):

        text = li.get_text(" ", strip=True)

        if ":" in text:

            key, value = text.split(":", 1)

            key = key.strip().lower()
            value = value.strip()

            if key == "content":
                parsed["content"] = value

            elif key == "color":
                parsed["color_description"] = value

            elif key == "color code":
                parsed["color_code"] = value

            elif "yarn weight" in key:
                parsed["yarn_weight_details"] = value

            elif "recommended knitting needles" in key:
                parsed["knitting_needles"] = value

            elif "knit gauge" in key:
                parsed["knit_gauge"] = value

            elif "recommended crochet hook" in key:
                parsed["crochet_hook"] = value

            elif "crochet gauge" in key:
                parsed["crochet_gauge"] = value

            elif "skein weight" in key:
                parsed["skein_weight"] = value

            elif "skein yardage" in key:
                parsed["skein_yardage"] = value

            elif key == "quantity":
                parsed["quantity"] = value

    # Find the care section and capture any following list items.
    care_tag = None
    for tag in soup.find_all():
        text = tag.get_text(" ", strip=True).strip().lower()
        if text == "care" or text.startswith("care:"):
            care_tag = tag
            break

    if care_tag is not None:
        for sibling in care_tag.find_next_siblings():
            if sibling.name == "ul":
                for li in sibling.find_all("li"):
                    care_lines.append(li.get_text(" ", strip=True))
                break
            if sibling.name == "li":
                care_lines.append(sibling.get_text(" ", strip=True))
            # stop if we reach a new section heading or a blank paragraph after care
            if sibling.name in {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6"} and "care" not in sibling.get_text(" ", strip=True).strip().lower():
                # continue until we hit a new named section only if it contains text
                if sibling.get_text(" ", strip=True).strip():
                    continue

    parsed["care_instructions"] = " | ".join(care_lines)

    return parsed


def make_product_url(pdp_url):

    if not pdp_url:
        return ""

    return BASE_URL + pdp_url


# =========================================================
# LOAD DATA
# =========================================================

with open(INPUT_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)
    all_products_raw = []
    for obj in data:
        try:
            hits = obj['props']['pageProps']['serverState']['initialResults']['HLNextGenEcommIndex_prd']['results'][0]['hits']
            all_products_raw.extend(hits)
        except (KeyError, IndexError, TypeError):
            pass

# =========================================================
# OUTPUT TABLES
# =========================================================

products_rows = []
variants_rows = []
search_metadata_rows = []
price_history_rows = []

# =========================================================
# PROCESS PRODUCTS
# =========================================================

for product in all_products_raw:

    details = parse_details(product.get("details"))

    product_url = make_product_url(product.get("pdpUrl"))

    product_id = product.get("productID")
    product_name = product.get("productName")

    # -----------------------------------------------------
    # PRODUCT TABLE
    # -----------------------------------------------------

    product_row = {

        # IDs
        "product_id": product_id,
        "product_key": product.get("productKey"),
        "object_id": product.get("objectID"),
        "display_sku": product.get("sku"),

        # Basic Info
        "product_name": product_name,
        "display_name": product.get("name"),
        "brand": product.get("brand"),

        # Pricing
        "lowest_original_price": product.get("product.lowestOriginalPrice"),
        "highest_original_price": product.get("product.highestOriginalPrice"),
        "lowest_price": product.get("product.lowestPrice"),
        "highest_price": product.get("product.highestPrice"),
        "lowest_discounted_price": product.get("product.lowestDiscountedPrice"),
        "highest_discounted_price": product.get("product.highestDiscountedPrice"),

        # Stock
        "in_stock": product.get("product.isInStock"),
        "is_new": product.get("product.isNew"),
        "on_sale": product.get("on_sale"),
        "availability": product.get("availability"),

        # Variants
        "active_variant_count": product.get("activeVariantCount"),

        # Yarn Info
        "fiber": product.get("fiber"),
        "yarn_weight": product.get("yarn-weight"),
        "yarn_content": ", ".join(product.get("yarn-content", [])),
        "color_family": product.get("color-family"),

        # Parsed Details
        "content": details["content"],
        
        "color_code": details["color_code"],
        "knitting_needles": details["knitting_needles"],
        "knit_gauge": details["knit_gauge"],
        "crochet_hook": details["crochet_hook"],
        "crochet_gauge": details["crochet_gauge"],
        "skein_weight": details["skein_weight"],
        "skein_yardage": details["skein_yardage"],
        "quantity": details["quantity"],
        "care_instructions": details["care_instructions"],

        # Metadata
        "department": product.get("department"),
        "category": product.get("category"),
        "subcategory": product.get("subcategory"),

        # Ratings
        "rating_average": product.get("ratings.average"),
        "rating_count": product.get("ratings.count"),

        # URLs
        "product_url": product_url,
        "image_url": (
            product.get("images", [{}])[0].get("url")
            if product.get("images")
            else ""
        ),

        # Description
        "description": clean_html(
            product.get("product.description")
        ),

        # Tracking
        "days_online": product.get("daysOnline"),
        "last_modified_at": product.get("lastModifiedAt")
    }

    products_rows.append(product_row)

    # -----------------------------------------------------
    # VARIANTS TABLE
    # -----------------------------------------------------

    picker = product.get("picker", [])

    if picker:

        for variant in picker:

            variants_rows.append({

                "product_id": product_id,
                "product_name": product_name,
                "brand": product.get("brand"),

                "variant_color": variant.get("color"),
                "variant_key": variant.get("variantKey"),

                "display_color": product.get("color"),

                "display_sku": product.get("sku"),

                "product_url": product_url,

                "in_stock": product.get("product.isInStock"),

                "fiber": product.get("fiber"),
                "yarn_weight": product.get("yarn-weight"),

                "color_family": product.get("color-family")
            })

    else:

        variants_rows.append({

            "product_id": product_id,
            "product_name": product_name,
            "brand": product.get("brand"),

            "variant_color": product.get("color"),
            "variant_key": "",

            "display_color": product.get("color"),

            "display_sku": product.get("sku"),

            "product_url": product_url,

            "in_stock": product.get("product.isInStock"),

            "fiber": product.get("fiber"),
            "yarn_weight": product.get("yarn-weight"),

            "color_family": product.get("color-family")
        })

    # -----------------------------------------------------
    # SEARCH METADATA TABLE
    # -----------------------------------------------------

    metadata_row = {

        "product_id": product_id,
        "product_name": product_name,

        "brand": product.get("brand"),
        "fiber": product.get("fiber"),
        "yarn_weight": product.get("yarn-weight"),

        "department": product.get("department"),
        "category": product.get("category"),
        "subcategory": product.get("subcategory"),

        "color_family": product.get("color-family"),

        "keywords": product.get("keywords"),

        "availability": product.get("availability"),

        "on_sale": product.get("on_sale"),

        "in_stock": product.get("product.isInStock"),

        "is_new": product.get("product.isNew")
    }

    search_metadata_rows.append(metadata_row)

    # -----------------------------------------------------
    # PRICE HISTORY TABLE
    # -----------------------------------------------------

    price_history_rows.append({

        "product_id": product_id,
        "product_name": product_name,

        "current_price": product.get("product.lowestPrice"),

        "original_price": product.get("product.lowestOriginalPrice"),

        "discounted_price": product.get("product.lowestDiscountedPrice"),

        "on_sale": product.get("on_sale"),

        "last_modified_at": product.get("lastModifiedAt")
    })

# =========================================================
# DATAFRAMES
# =========================================================

products_df = pd.DataFrame(products_rows)
variants_df = pd.DataFrame(variants_rows)
search_df = pd.DataFrame(search_metadata_rows)
price_df = pd.DataFrame(price_history_rows)

# =========================================================
# CLEANUP
# =========================================================

products_df.drop_duplicates(subset=["product_id"], inplace=True)

variants_df.drop_duplicates(
    subset=["product_id", "variant_color"],
    inplace=True
)

search_df.drop_duplicates(subset=["product_id"], inplace=True)

# =========================================================
# EXPORT CSV FILES
# =========================================================

output_dir = Path("hobby_lobby_output")
output_dir.mkdir(exist_ok=True)

products_df.to_csv(
    output_dir / "products_master.csv",
    index=False
)

variants_df.to_csv(
    output_dir / "variants_master.csv",
    index=False
)

search_df.to_csv(
    output_dir / "search_metadata.csv",
    index=False
)

price_df.to_csv(
    output_dir / "price_history.csv",
    index=False
)


# =========================================================
# FINISHED
# =========================================================

print("=" * 50)
print("DONE")
print("=" * 50)

print(f"Products: {len(products_df)}")
print(f"Variants: {len(variants_df)}")
print(f"Metadata Rows: {len(search_df)}")
print(f"Price Rows: {len(price_df)}")

print("\nFiles saved to:")
print(output_dir.resolve())