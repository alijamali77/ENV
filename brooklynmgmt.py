# brooklynmgmt.py
import time
from scrapingClass import Scraping
from uploader import send_person

TIME_WAIT = 15
RESOURCE = "brooklynmgmt.com.au"

urls = {
    "families": "https://brooklynmgmt.com.au/talent-category/families/",
    "women": "https://brooklynmgmt.com.au/talent-category/women/",
    "men": "https://brooklynmgmt.com.au/talent-category/men/",
    "non-binary": "https://brooklynmgmt.com.au/talent-category/non-binary/"
}

def map_gender(cat: str):
    if cat == "women":
        return "female"
    if cat == "men":
        return "male"
    if cat == "non-binary":
        return "non-binary"
    if cat == "families":
        return "N/A"   # چون خانواده هست، gender مشخص نیست
    return "N/A"

def to_float_or_none(v: str):
    try:
        if v is None:
            return None
        s = str(v).lower().replace("cm","").strip()
        return float(s) if s else None
    except:
        return None

def is_valid_image_url(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False
    u = url.lower()
    if url.startswith('data:'):
        return False
    if len(url) < 10:
        return False
    if any(p in u for p in ['placeholder','blank','empty','logo','icon','favicon']):
        return False
    if not (u.startswith('http://') or u.startswith('https://')):
        return False
    if not any(p in u for p in ['.jpg','.jpeg','.png','.webp','.gif','wp-content/uploads']):
        return False
    return True

def load_all_cards(bly, selector="article.model h3.entry-title a", max_tries=20, wait_time=3):
    """اسکرول میکنه و صبر میکنه تا همه کارت‌ها لود بشن"""
    seen_count = 0
    same_count_retries = 0

    for i in range(max_tries):
        bly.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(wait_time)

        cards = bly.take_all_items(selector)
        if len(cards) > seen_count:
            print(f"[brooklyn] scroll {i+1}: loaded {len(cards)} cards so far...")
            seen_count = len(cards)
            same_count_retries = 0
        else:
            same_count_retries += 1

        if same_count_retries >= 3:
            break

    return bly.take_all_items(selector)

def load_all_images(bly, selectors, max_tries=20, wait_time=2):
    """اسکرول میکنه و صبر میکنه تا همه عکس‌ها لود بشن"""
    collected = []
    seen = set()
    last_count = 0
    same_retries = 0

    for i in range(max_tries):
        bly.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(wait_time)

        for selector in selectors:
            try:
                elements = bly.take_all_items(selector)
                for el in elements:
                    if el.tag_name.lower() == "a":
                        href = el.get_attribute("href")
                        if href and is_valid_image_url(href) and href not in seen:
                            seen.add(href)
                            collected.append(href)
                    else:
                        for attr in ["src", "data-lazy-src", "data-src", "data-lazy-srcset", "srcset"]:
                            v = el.get_attribute(attr)
                            if not v:
                                continue
                            if attr.endswith("srcset") and "," in v:
                                v = v.split(",")[0].strip().split(" ")[0]
                            if is_valid_image_url(v) and v not in seen:
                                seen.add(v)
                                collected.append(v)
                                break
            except:
                continue

        if len(collected) > last_count:
            print(f"[brooklyn] scroll {i+1}: collected {len(collected)} images so far...")
            last_count = len(collected)
            same_retries = 0
        else:
            same_retries += 1

        if same_retries >= 3:
            break

    return collected

def run_brooklynmgmt():
    for category, list_url in urls.items():
        print(f"[brooklyn] === {category} ===")
        bly = Scraping(list_url)
        time.sleep(10)

        print("[brooklyn] scrolling to load all models...")
        cards = load_all_cards(bly, "article.model h3.entry-title a", max_tries=30, wait_time=2)

        if not cards:
            print(f"[brooklyn] no cards for {category}")
            bly.close()
            continue

        profile_links = []
        names = []
        for card in cards:
            try:
                profile_links.append(card.get_attribute("href"))
                names.append(card.text.strip())
            except Exception:
                continue

        print(f"[brooklyn] found {len(profile_links)} profiles in {category}")

        for idx, profile_url in enumerate(profile_links):
            try:
                name = names[idx] if idx < len(names) else None
                if not name:
                    continue

                for attempt in range(3):
                    try:
                        bly.driver.get(profile_url)
                        time.sleep(5)
                        if "brooklynmgmt.com.au" not in bly.driver.current_url:
                            raise Exception("Navigation failed")
                        break
                    except Exception as e:
                        if attempt == 2:
                            raise
                        time.sleep(2)

                # جزئیات مدل
                details = {
                    "name": name,
                    "gender": map_gender(category),
                    "height": None,
                    "weight": None,
                    "hair": "N/A",
                    "eyes": "N/A",
                    "dress": "N/A",
                    "shoe": "N/A",
                }

                for li in bly.take_all_items(".model-details ul li"):
                    try:
                        text = li.text.strip()
                        if ":" in text:
                            label, value = text.split(":", 1)
                            label = label.strip().lower()
                            if label in details:
                                details[label] = value.strip()
                    except Exception:
                        continue

                # تصاویر
                image_selectors = [
                    ".folio-gallery a",
                    ".folio-gallery img",
                    ".gallery img",
                    ".model-gallery img",
                    ".portfolio img",
                    "article.model img",
                    ".model img",
                    "figure img",
                    ".wp-post-image"
                ]

                print(f"[brooklyn] scrolling images for {details['name']}...")
                collected = load_all_images(bly, image_selectors, max_tries=30, wait_time=2)

                ok = send_person(
                    name=details["name"],
                    resource=RESOURCE,
                    photos=collected,
                    gender=details["gender"],
                    height=to_float_or_none(details["height"]),
                    hair=details["hair"],
                    eyes=details["eyes"],
                    dress=details["dress"],
                    shoe=details["shoe"],
                )
                if ok:
                    print(f"[brooklyn] ✅ sent: {details['name']} ({len(collected)} photos)")
                else:
                    print(f"[brooklyn] ❌ send failed: {details['name']}")

            except Exception as e:
                print(f"[brooklyn] error @{idx+1}: {e}")
                continue

        bly.close()
        print(f"[brooklyn] finished {category}")

if __name__ == "__main__":
    run_brooklynmgmt()
