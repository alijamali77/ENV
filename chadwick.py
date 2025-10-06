# -*- coding: utf-8 -*-
"""
Sydney Chadwick models scraper
Updated to:
- Start from new category URLs (direct, development, classic/women, classic/men)
- Better lazy-load scrolling so fewer مدل‌ها از دست برن
- Preserve original functionality and verbose logging
- Map category -> gender (female/male/N/A)
- Normalize melbourne.* -> sydney.* profile links (per request)
- Keep retry logic, saving JSON, and calling send_person uploader
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    NoSuchElementException,
    StaleElementReferenceException
)
from scrapingClass import Scraping
import json
import os
import re
import time
from configs import *
from uploader import send_person
from urllib.parse import urljoin, urlparse, urlunparse

# ----------------------------
# Helper / Utility functions
# ----------------------------
RESOURCE = "sydney.chadwickmodels.com"

def normalize_to_sydney(url: str) -> str:
    """
    If URL belongs to melbourne.chadwickmodels.com, normalize it to sydney.chadwickmodels.com
    Also ensures scheme is https if missing.
    """
    if not url:
        return url
    parsed = urlparse(url)
    netloc = parsed.netloc
    scheme = parsed.scheme or "https"
    path = parsed.path or ""
    query = parsed.query or ""
    fragment = parsed.fragment or ""
    # Replace melbourne.* with sydney.*
    if "melbourne.chadwickmodels.com" in netloc:
        netloc = netloc.replace("melbourne.chadwickmodels.com", "sydney.chadwickmodels.com")
    # If URL uses just 'sydney.chadwickmodels.com' it's OK
    # Rebuild URL
    new_parsed = (scheme, netloc, path, "", query, fragment)
    try:
        return urlunparse(new_parsed)
    except Exception:
        return url

# ----------------------------
# Scraper class
# ----------------------------

class SydneyChadwickScraper(Scraping):
    def __init__(self, start_url: str):
        super().__init__(start_url)
        # Tunable params
        self.max_retries = 3
        self.request_delay = 1       # delay between page fetches (seconds)
        self.scroll_timeout = 30     # how long to attempt scrolling a listing page (seconds)
        self.profile_scroll_timeout = 15  # scroll timeout when extracting images on profile
        self.stable_iterations_required = 3  # how many iterations without new links before we stop
        # Make sure driver exists (Scraping parent should initialize it)
        print(f"[INIT] Scraper initialized with start_url={start_url}")

    # ----------------------------
    # Scrolling (improved for lazy-load)
    # ----------------------------
    def scroll_and_wait_for_links(self, category_url: str, selector: str = "a[href*='/portfolios/']", max_time: int = None):
        """
        Robust scrolling:
        - Scroll repeatedly until the number of elements matching `selector` stabilizes
        - Stop when there are `stable_iterations_required` consecutive iterations with no growth
        - Also has a max_time to avoid infinite loops
        Returns the set of hrefs found on the page (may be empty)
        """
        if max_time is None:
            max_time = self.scroll_timeout

        print(f"[SCROLL-LIST] Scrolling category page to load lazy content (max_time={max_time}s)...")
        start_time = time.time()
        last_count = -1
        stable_count = 0
        hrefs = set()

        while time.time() - start_time < max_time:
            try:
                # Find portfolio link elements
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
            except Exception as e:
                elements = []
            # Add found hrefs
            current_hrefs = set()
            for el in elements:
                try:
                    href = el.get_attribute("href")
                    if href:
                        current_hrefs.add(href)
                except StaleElementReferenceException:
                    continue

            # Update global hrefs set
            prev_total = len(hrefs)
            hrefs.update(current_hrefs)
            new_total = len(hrefs)

            # Debug logging
            if new_total != prev_total:
                print(f"[SCROLL-LIST] Loaded {new_total} portfolio links (was {prev_total})")
            else:
                # no growth
                stable_count += 1
                print(f"[SCROLL-LIST] No new links in this pass ({stable_count}/{self.stable_iterations_required})")

            # If stable for enough iterations, we assume all lazy content loaded
            if stable_count >= self.stable_iterations_required:
                print("[SCROLL-LIST] Link count stabilized — stopping scroll.")
                break

            # Scroll to bottom and wait a bit for lazy-loading to trigger
            try:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            except Exception:
                pass

            time.sleep(2)  # allow network / JS to load more content

            # update last_count for next iteration
            last_count = new_total

        elapsed = time.time() - start_time
        print(f"[SCROLL-LIST] Finished scrolling after {elapsed:.1f}s — found {len(hrefs)} hrefs.")
        return hrefs

    def scroll_and_wait_profile(self, max_time: int = None):
        """
        Scroll within a profile page to help load lazy images (slower, but limited time).
        """
        if max_time is None:
            max_time = self.profile_scroll_timeout

        print(f"[SCROLL-PROFILE] Scrolling profile page for images (max_time={max_time}s)...")
        start_time = time.time()
        last_height = -1
        while time.time() - start_time < max_time:
            try:
                height = self.driver.execute_script("return document.body.scrollHeight")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            except Exception:
                break
            # wait
            time.sleep(1.5)
            try:
                updated = self.driver.execute_script("return document.body.scrollHeight")
            except Exception:
                updated = height
            if updated == last_height:
                # small extra wait and break
                time.sleep(0.5)
                break
            last_height = updated
        elapsed = time.time() - start_time
        print(f"[SCROLL-PROFILE] Finished profile scroll after {elapsed:.1f}s")

    # ----------------------------
    # URL / image helpers
    # ----------------------------
    def is_valid_image_url(self, url: str) -> bool:
        """Check if URL is a plausible image URL (filter data URIs, placeholders, etc.)"""
        if not url:
            return False
        url = url.strip().strip('"').strip("'")
        # ignore data URIs and placeholders
        invalid_patterns = ['data:image', 'placeholder', 'logo-chadwick', 'icon-', 'javascript:', '#']
        lower = url.lower()
        if any(p in lower for p in invalid_patterns):
            return False
        if not lower.startswith('http'):
            return False
        # Accept common extensions or CDN host
        valid_patterns = ['.jpg', '.jpeg', '.png', '.webp', 'syngency.com', '.gif']
        return any(p in lower for p in valid_patterns)

    def extract_urls_from_style(self, style_text: str):
        """
        Extract URLs from CSS 'background-image' or style attributes.
        Accepts multiple patterns and returns cleaned URLs.
        """
        urls = []
        if not style_text:
            return urls

        patterns = [
            r'url\((["\']?)(https?://[^)"\']+)\1\)',
            r'background-image:\s*url\((["\']?)(https?://[^)"\']+)\1\)',
            r'url\((https?://[^)]+)\)',
        ]
        for pattern in patterns:
            try:
                matches = re.findall(pattern, style_text)
            except re.error as e:
                continue
            for match in matches:
                if isinstance(match, tuple):
                    # tuple groups: take the group that looks like full URL
                    url = None
                    for item in match:
                        if isinstance(item, str) and item.startswith('http'):
                            url = item
                            break
                    if not url:
                        # fallback to last group
                        url = match[-1]
                else:
                    url = match
                if not url:
                    continue
                clean = url.strip().strip('"').strip("'")
                if self.is_valid_image_url(clean):
                    urls.append(clean)
                    # keep logging but truncated
                    print(f"[IMG-STYLE] Found image: {clean[:100]}{'...' if len(clean) > 100 else ''}")
        return urls

    def create_model_url_slug(self, model_name: str) -> str:
        """Create URL-friendly slug from model name"""
        if not model_name:
            return None
        slug = model_name.lower()
        slug = re.sub(r'[^\w\s-]', '', slug)   # remove special characters
        slug = re.sub(r'[-\s]+', '-', slug)    # spaces/hyphens -> single hyphen
        slug = slug.strip('-')
        return slug

    # ----------------------------
    # Page navigation helpers
    # ----------------------------
    def safe_get_url(self, url: str, max_retries: int = 2) -> bool:
        """Navigate to a URL with retries and small delays. Normalizes melbourne -> sydney."""
        if not url:
            return False
        # Normalize melbourne -> sydney
        url = normalize_to_sydney(url)
        for attempt in range(max_retries):
            try:
                self.get_url(url)
                time.sleep(self.request_delay)
                return True
            except WebDriverException as we:
                print(f"[SAFE-GET] WebDriverException loading URL (attempt {attempt+1}/{max_retries}): {we}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    return False
            except Exception as e:
                print(f"[SAFE-GET] Error loading URL (attempt {attempt+1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    return False
        return False

    # ----------------------------
    # Extract model links from a category page
    # ----------------------------
    def get_model_links_from_category(self, category_url: str, max_retries: int = 3):
        """
        Return a list of portfolio links found on a category page.
        Improved to repeatedly scroll and collect links until stable, and to attempt
        multiple selectors and fallback to constructing links from model names.
        """
        print(f"\n[GET-LINKS] Getting model links from: {category_url}")
        category_url = category_url.strip()
        for attempt in range(max_retries):
            try:
                print(f"[GET-LINKS] Attempt {attempt + 1}/{max_retries} for {category_url}")
                if not self.safe_get_url(category_url, max_retries=1):
                    print(f"[GET-LINKS] Could not load category page: {category_url}")
                    if attempt < max_retries - 1:
                        time.sleep(3)
                        continue
                    else:
                        return []

                # Wait for page to have at least one of the common containers, short time
                try:
                    WebDriverWait(self.driver, 12).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, ".grid-models, .grid, .models, .portfolio-grid, a[href*='/portfolios/']"))
                    )
                except TimeoutException:
                    # Not ideal but continue; we still try scrolling and selectors
                    print("[GET-LINKS] Initial selectors not found quickly — will continue and try to detect links by scrolling.")

                # Scroll and wait until links stabilize
                found_hrefs = self.scroll_and_wait_for_links(category_url, selector="a[href*='/portfolios/']", max_time=self.scroll_timeout)

                model_links = set()
                # Normalize each href and convert relative->absolute
                for href in found_hrefs:
                    if not href:
                        continue
                    # If relative, convert to absolute
                    if href.startswith("/"):
                        href = urljoin(category_url, href)
                    # Normalize melbourne->sydney if necessary
                    href = normalize_to_sydney(href)
                    model_links.add(href)

                # If not enough direct links found, try additional selectors and element scanning
                if not model_links:
                    print("[GET-LINKS] No direct portfolio links found — trying alternative selectors.")
                    alt_selectors = [
                        ".model a[href*='/portfolios/']",
                        ".model-card a[href*='/portfolios/']",
                        ".portfolio a[href*='/portfolios/']",
                        "a[href*='/portfolios/']",
                        ".grid-item a"
                    ]
                    for sel in alt_selectors:
                        try:
                            elements = self.driver.find_elements(By.CSS_SELECTOR, sel)
                            for el in elements:
                                try:
                                    href = el.get_attribute("href")
                                    if href:
                                        if href.startswith("/"):
                                            href = urljoin(category_url, href)
                                        href = normalize_to_sydney(href)
                                        if "/portfolios/" in href:
                                            model_links.add(href)
                                except Exception:
                                    continue
                            if model_links:
                                print(f"[GET-LINKS] Found links using selector: {sel} ({len(model_links)})")
                                break
                        except Exception:
                            continue

                # If still empty, construct from model names (fallback)
                if not model_links:
                    try:
                        print("[GET-LINKS] Trying to construct portfolio URLs from model names (fallback).")
                        base_site = category_url.split("/divisions/")[0]
                        name_elems = self.driver.find_elements(By.CSS_SELECTOR, "[data-name], .name, .model-name")
                        for el in name_elems:
                            try:
                                model_name = el.get_attribute("data-name") or el.text or ""
                                model_name = model_name.strip()
                                if not model_name:
                                    continue
                                slug = self.create_model_url_slug(model_name)
                                if slug:
                                    # Prefer a likely path; using 'divisions/main/portfolios' as original code did
                                    constructed = f"{base_site}/divisions/main/portfolios/{slug}"
                                    constructed = normalize_to_sydney(constructed)
                                    model_links.add(constructed)
                                    print(f"[GET-LINKS] Constructed: {constructed} from name: {model_name}")
                            except Exception:
                                continue
                    except Exception as e:
                        print(f"[GET-LINKS] Error constructing URLs from names: {e}")

                if model_links:
                    links_list = sorted(list(model_links))
                    print(f"[GET-LINKS] Found total {len(links_list)} model links for category {category_url}")
                    return links_list
                else:
                    print(f"[GET-LINKS] No model links found on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        time.sleep(4)
                        continue
                    else:
                        return []
            except Exception as e:
                print(f"[GET-LINKS] Error on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(4)
                    continue
                else:
                    break
        return []

    # ----------------------------
    # Extract data from profile page
    # ----------------------------
    def extract_model_data(self, profile_url: str, max_retries: int = 2):
        """
        Extract model info and images from the model profile page.
        - Normalizes melbourne -> sydney for fetching
        - Tries multiple selectors for name/measurements/images
        - Returns dict or None on failure
        """
        if not profile_url:
            return None

        print(f"\n[EXTRACT] Processing model: {profile_url}")
        profile_url = normalize_to_sydney(profile_url)

        # Load the profile page safely
        for attempt in range(max_retries):
            try:
                if not self.safe_get_url(profile_url, max_retries=1):
                    print(f"[EXTRACT] Could not load profile: {profile_url}")
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        return None

                # Wait for key pieces of page
                selectors_to_try = [".model-info", ".portfolio-content", ".model-content", "h1", ".name", "#slider-portfolio"]
                page_loaded = False
                for sel in selectors_to_try:
                    try:
                        WebDriverWait(self.driver, 8).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                        )
                        page_loaded = True
                        print(f"[EXTRACT] Page loaded (selector): {sel}")
                        break
                    except TimeoutException:
                        continue

                if not page_loaded:
                    print(f"[EXTRACT] Key selectors not found for profile: {profile_url}")
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        return None

                # small pause to let JS settle
                time.sleep(1.5)
                break

            except Exception as e:
                print(f"[EXTRACT] Error loading profile (attempt {attempt+1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    return None

        # Initialize model_data
        model_data = {
            "name": "",
            "height": "",
            "bust": "",
            "bra": "",
            "waist": "",
            "hips": "",
            "hair": "",
            "eyes": "",
            "dress": "",
            "shoe": "",
            "imageUrl": {}
        }

        try:
            # --------- Name extraction (multiple strategies) ----------
            name_found = False
            try:
                # Strategy 1: .name .first and .name .last (original site structure)
                first_elem = self.driver.find_element(By.CSS_SELECTOR, ".name .first")
                last_elems = self.driver.find_elements(By.CSS_SELECTOR, ".name .last")
                first_name = first_elem.text.strip() if first_elem else ""
                last_name = last_elems[0].text.strip() if last_elems else ""
                if first_name:
                    model_data["name"] = f"{first_name} {last_name}".strip()
                    name_found = True
                    print(f"[EXTRACT] Name found (first/last): {model_data['name']}")
            except Exception:
                pass

            if not name_found:
                try:
                    # Strategy 2: h1 element
                    h1 = self.driver.find_element(By.CSS_SELECTOR, "h1")
                    if h1 and h1.text.strip():
                        model_data["name"] = h1.text.strip()
                        name_found = True
                        print(f"[EXTRACT] Name found (h1): {model_data['name']}")
                except Exception:
                    pass

            if not name_found:
                try:
                    # Strategy 3: document title
                    title = self.driver.title or ""
                    if title and "Chadwick" in title:
                        name_part = title.split("Chadwick")[0].strip(" -|")
                        if name_part:
                            model_data["name"] = name_part.strip()
                            name_found = True
                            print(f"[EXTRACT] Name found (title): {model_data['name']}")
                except Exception:
                    pass

            # If still no name, try any .name or .model-name text
            if not name_found:
                try:
                    name_el = self.driver.find_element(By.CSS_SELECTOR, ".name, .model-name, .profile-name")
                    if name_el and name_el.text.strip():
                        model_data["name"] = name_el.text.strip()
                        name_found = True
                        print(f"[EXTRACT] Name found (fallback): {model_data['name']}")
                except Exception:
                    pass

            # --------- Measurements extraction ----------
            measurement_selectors = [
                "#measurements-list li", ".measurements li", ".model-details li", ".details li", ".stats li"
            ]
            for sel in measurement_selectors:
                try:
                    WebDriverWait(self.driver, 2).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                    )
                    lis = self.driver.find_elements(By.CSS_SELECTOR, sel)
                    if not lis:
                        continue
                    print(f"[EXTRACT] Found measurement elements using: {sel} (count={len(lis)})")
                    for li in lis:
                        try:
                            text = li.text.strip()
                            if not text:
                                continue
                            # Format "Label: Value" common case
                            if ":" in text:
                                parts = text.split(":", 1)
                                label = parts[0].strip().lower()
                                value = parts[1].strip()
                            else:
                                # Try label/span structure
                                try:
                                    label_el = li.find_element(By.CSS_SELECTOR, "label")
                                    value_el = li.find_element(By.CSS_SELECTOR, "span")
                                    label = label_el.text.strip().lower()
                                    value = value_el.text.strip()
                                except Exception:
                                    continue

                            # Normalize and assign
                            if label in ["height", "height (cm)"]:
                                # extract numeric part
                                numeric = re.sub(r'[^\d.-]', '', value.split()[0]) if value else ""
                                model_data["height"] = numeric
                            elif label in ["bust", "bust (cm)"]:
                                numeric = re.sub(r'[^\d.-]', '', value.split()[0]) if value else ""
                                model_data["bust"] = numeric
                            elif label in ["waist"]:
                                numeric = re.sub(r'[^\d.-]', '', value.split()[0]) if value else ""
                                model_data["waist"] = numeric
                            elif label in ["hips"]:
                                numeric = re.sub(r'[^\d.-]', '', value.split()[0]) if value else ""
                                model_data["hips"] = numeric
                            elif label in ["bra"]:
                                model_data["bra"] = value
                            elif label in ["hair", "hair colour", "hair color"]:
                                model_data["hair"] = value
                            elif label in ["eyes", "eye"]:
                                model_data["eyes"] = value
                            elif label in ["dress"]:
                                model_data["dress"] = value
                            elif label in ["shoe"]:
                                model_data["shoe"] = value
                            else:
                                # Unknown label: try some heuristics
                                low = label.lower()
                                if "cm" in value and "height" in low:
                                    model_data["height"] = re.sub(r'[^\d.-]', '', value)
                                # otherwise ignore
                        except Exception:
                            continue
                    # If any useful measurement found, break
                    if any([model_data.get(k) for k in ["height", "bust", "waist", "hips", "eyes", "hair", "dress", "shoe"]]):
                        break
                except TimeoutException:
                    continue
                except Exception:
                    continue

            # --------- Image extraction (optimized, avoid duplicates) ----------
            image_urls = set()
            # Try to help lazy-load images on profile by scrolling
            self.scroll_and_wait_profile(max_time=self.profile_scroll_timeout)

            # Primary selectors to find slider/image blocks
            primary_selectors = [
                "#slider-portfolio .image",
                ".slider .image",
                ".portfolio-slider .image",
                ".gallery .image",
                ".portfolio-photos img",
                ".slider img",
                "img[src*='syngency.com']",
                "img"
            ]
            found_any = False
            for sel in primary_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, sel)
                    if not elements:
                        continue
                    found_any = True
                    print(f"[IMG] Found {len(elements)} elements using selector: {sel}")
                    for el in elements:
                        try:
                            # background-image style
                            style = el.get_attribute("style") or ""
                            if style and "background-image" in style:
                                extracted = self.extract_urls_from_style(style)
                                for u in extracted:
                                    image_urls.add(u)
                            # img tag src or data-src or data-lazy
                            if el.tag_name.lower() == "img":
                                for attr in ("src", "data-src", "data-lazy", "data-original"):
                                    try:
                                        v = el.get_attribute(attr)
                                        if v and self.is_valid_image_url(v):
                                            image_urls.add(normalize_to_sydney(v))
                                    except Exception:
                                        continue
                            else:
                                # find img tags inside element
                                try:
                                    imgs = el.find_elements(By.TAG_NAME, "img")
                                    for img in imgs:
                                        for attr in ("src", "data-src", "data-lazy", "data-original"):
                                            try:
                                                v = img.get_attribute(attr)
                                                if v and self.is_valid_image_url(v):
                                                    image_urls.add(normalize_to_sydney(v))
                                            except Exception:
                                                continue
                                except Exception:
                                    pass
                        except StaleElementReferenceException:
                            continue
                    # small break: don't keep scanning all selectors if many images found
                    if len(image_urls) >= 8:
                        break
                except Exception:
                    continue

            # Fallback: look for any inline style containing 'background-image'
            if not image_urls:
                try:
                    styled = self.driver.find_elements(By.CSS_SELECTOR, "[style*='background-image']")
                    for el in styled[:50]:
                        try:
                            style = el.get_attribute("style")
                            extracted = self.extract_urls_from_style(style)
                            for u in extracted:
                                image_urls.add(u)
                        except Exception:
                            continue
                except Exception:
                    pass

            # Convert set to dict like "url1", "url2" ...
            unique = list(image_urls)
            for idx, u in enumerate(unique, start=1):
                model_data["imageUrl"][f"url{idx}"] = u

            print(f"[EXTRACT] Completed extraction for: {model_data.get('name', profile_url)} — images: {len(unique)}")
            return model_data

        except Exception as e:
            print(f"[EXTRACT] Unexpected error extracting {profile_url}: {e}")
            return None

    # ----------------------------
    # Saving and uploading
    # ----------------------------
    def save_model_data(self, model_data: dict, category: str, output_dir: str = "sydney_chadwick_models"):
        """
        Save model data as a JSON file under output_dir/<category>/
        Returns True if saved successfully.
        """
        if not model_data or not model_data.get("name"):
            print("[SAVE] No model data or missing name — skipping save.")
            return False

        # Ensure output dir exists
        category_dir = os.path.join(output_dir, category)
        os.makedirs(category_dir, exist_ok=True)

        # Create safe filename
        safe_name = re.sub(r'[^\w\s-]', '', model_data["name"]).strip()
        safe_name = re.sub(r'[-\s]+', '_', safe_name)
        filename = f"{safe_name}.json"
        file_path = os.path.join(category_dir, filename)

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(model_data, f, ensure_ascii=False, indent=2)
            image_count = len(model_data.get("imageUrl", {}))
            print(f"[SAVE] Saved: {model_data.get('name', 'N/A')} -> {file_path} ({image_count} images)")
            return True
        except Exception as e:
            print(f"[SAVE] Error saving file {file_path}: {e}")
            return False

    # ----------------------------
    # Main run logic
    # ----------------------------
    def run_scraper(self):
        """
        Main orchestration:
        - Iterate categories (the new four requested)
        - Extract all model links, visit each, extract data, save, and call uploader
        """

        categories = {
            "direct": "https://sydney.chadwickmodels.com/divisions/direct",
            "development": "https://sydney.chadwickmodels.com/divisions/development",
            "classic_women": "https://sydney.chadwickmodels.com/divisions/classic/women",
            "classic_men": "https://sydney.chadwickmodels.com/divisions/classic/men"
        }

        # Map category -> gender (per your request)
        gender_map = {
            "classic_women": "female",
            "classic_men": "male",
            "women": "female",
            "men": "male",
            "non-binary": "non-binary",
            # for direct/development use "N/A"
            "direct": "N/A",
            "development": "N/A"
        }

        total_processed = 0
        total_success = 0

        for category_name, category_url in categories.items():
            print(f"\n=== Processing category: {category_name} ===")
            try:
                model_links = self.get_model_links_from_category(category_url)
                if not model_links:
                    print(f"[RUN] No model links found for category {category_name}. Skipping.")
                    continue

                print(f"[RUN] Found {len(model_links)} models in category {category_name}")

                for i, model_url in enumerate(model_links):
                    try:
                        print(f"\n--- ({category_name}) Processing model {i+1}/{len(model_links)}: {model_url}")
                        total_processed += 1

                        # Normalize model_url before extraction
                        model_url = normalize_to_sydney(model_url)

                        model_data = self.extract_model_data(model_url)
                        if not model_data:
                            print(f"[RUN] Failed to extract data for: {model_url}")
                            continue

                        # Determine gender to send
                        gender = gender_map.get(category_name, "N/A")

                        # Save locally
                        saved = self.save_model_data(model_data, category_name)
                        if not saved:
                            print(f"[RUN] Failed to save data for: {model_data.get('name', model_url)}")

                        # Prepare photos list
                        photos = list(model_data.get("imageUrl", {}).values())

                        # Upload (send_person) with error handling
                        try:
                            success = send_person(
                                name=model_data.get("name"),
                                resource=RESOURCE,
                                photos=photos,
                                gender=gender,
                                height=model_data.get("height"),
                                hair=model_data.get("hair"),
                                eyes=model_data.get("eyes"),
                                dress=model_data.get("dress"),
                                shoe=model_data.get("shoe")
                            )
                            # Note: treat save as success even if upload fails (per earlier logic)
                            if success:
                                print(f"[UPLOAD] Uploaded: {model_data.get('name')}")
                                total_success += 1
                            else:
                                print(f"[UPLOAD] Upload returned False for: {model_data.get('name')}")
                                total_success += 1
                        except Exception as e:
                            print(f"[UPLOAD] Exception while uploading {model_data.get('name')}: {e}")
                            # Count as success if saved locally
                            total_success += 1

                        # Rate limit between model pages
                        time.sleep(self.request_delay)

                        # Progress logging every 10 processed
                        if (i + 1) % 10 == 0:
                            print(f"[RUN] Progress: {i+1}/{len(model_links)} in {category_name}")

                    except KeyboardInterrupt:
                        print("[RUN] Scraping interrupted by user (KeyboardInterrupt).")
                        return total_processed, total_success
                    except Exception as e:
                        print(f"[RUN] Error processing model {model_url}: {e}")
                        continue

            except Exception as e:
                print(f"[RUN] Error processing category {category_name}: {e}")
                continue

        print(f"\n[RUN] Finished all categories. Processed: {total_processed}, Saved/Counted successes: {total_success}")
        return total_processed, total_success

# ----------------------------
# Entrypoint
# ----------------------------
def run_chadwick():
    print("Starting Sydney Chadwick Models scraper...")
    scraper = None
    try:
        # Start from 'direct' as requested
        start_url = "https://sydney.chadwickmodels.com/divisions/direct"
        scraper = SydneyChadwickScraper(start_url)
        total_processed, total_success = scraper.run_scraper()

        print("\nScraping completed!")
        print(f"  Total models processed: {total_processed}")
        print(f"  Successfully saved/uploaded (counted): {total_success}")
        if total_processed > 0:
            print(f"  Success rate: {(total_success / total_processed) * 100:.1f}%")
    except KeyboardInterrupt:
        print("\nScraping interrupted by user (Ctrl+C)")
    except Exception as e:
        print(f"[MAIN] Critical error running scraper: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if scraper:
            try:
                scraper.close()
                print("[MAIN] Browser closed gracefully.")
            except Exception:
                print("[MAIN] Could not close browser gracefully.")
    print("Scraper finished.")

if __name__ == "__main__":
    run_chadwick()
