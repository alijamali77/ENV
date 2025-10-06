# import os
# import time
# import json
# import urllib.parse
# import re
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.common.action_chains import ActionChains
# from selenium.common.exceptions import TimeoutException, NoSuchElementException
# from scrapingClass import Scraping
# from uploader import send_person  # Import the uploader function

# TIME_WAIT = 20
# RESOURCE = "imgmodels.com"

# url = 'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=london'


# list_title = [
#     'a.directory__talentCategoryOption:nth-child(1)',  # Model
#     'a.directory__talentCategoryOption:nth-child(2)',  # Talent  
#     'a.directory__talentCategoryOption:nth-child(3)',  # Creative
#     'a.directory__talentCategoryOption:nth-child(4)'   # Athlete
# ]

# category_urls = [
   

#     # New cities (برای شهرهای جدید)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=london',  # Model (London)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=london',  # Talent (London)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=london',  # Creative (London)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=london',  # Athlete (London)

#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=los-angeles',  # Model (Los Angeles)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=los-angeles',  # Talent (Los Angeles)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=los-angeles',  # Creative (Los Angeles)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=los-angeles',  # Athlete (Los Angeles)

#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=new-york',  # Model (New York)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=new-york',  # Talent (New York)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=new-york',  # Creative (New York)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=new-york',  # Athlete (New York)

#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=paris',  # Model (Paris)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=paris',  # Talent (Paris)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=paris',  # Creative (Paris)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=paris',  # Athlete (Paris)

#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=sydney',  # Model (Sydney)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=sydney',  # Talent (Sydney)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=sydney',  # Creative (Sydney)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=sydney'   # Athlete (Sydney)
    
#      # Milan (قبلاً موجود بود)
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=milan',  # Model
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=milan',  # Talent
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=milan',  # Creative
#     'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=milan',  # Athlete

# ]



# def extract_actual_name(alt_text: str) -> str:
#     """استخراج نام واقعی از alt text"""
#     if alt_text.startswith("Portrait of "):
#         return alt_text[12:].strip()  # حذف "Portrait of "
#     return alt_text.strip()

# def format_name_for_url(name: str) -> str:
#     """تبدیل نام به فرمت URL"""
#     # حذف کاراکترهای غیر مجاز و تبدیل به lowercase
#     clean_name = re.sub(r'[^a-zA-Z0-9\s-]', '', name)
#     return clean_name.lower().replace(" ", "-")

# def build_profile_url(name: str) -> str:
#     """ساخت URL صحیح پروفایل"""
#     slug = format_name_for_url(name)
#     return f"https://imgmodels.com/directory/milan/{slug}/"

# def extract_model_details(driver):
#     """استخراج جزئیات مدل شامل قد و سایز کفش"""
#     details = {
#         'height': None,
#         'shoe': None
#     }
    
#     try:
#         print("[imgmodels] 📏 Extracting model details (height, shoe)...")
        
#         # استخراج قد (Height)
#         try:
#             height_selectors = [
#                 '.measurements__height span:not(.label)',
#                 '.talentDetails__measurements .measurements__height span:not(.label)',
#                 '.measurements__height p span:not(.label)'
#             ]
            
#             for selector in height_selectors:
#                 height_elements = driver.find_elements(By.CSS_SELECTOR, selector)
#                 if height_elements:
#                     for element in height_elements:
#                         text = element.text.strip()
#                         if text and text not in ['Height', '//']:
#                             # اولویت با CM
#                             if 'CM' in text.upper() or 'cm' in text.lower():
#                                 details['height'] = text
#                                 print(f"[imgmodels] 📏 Height found: {text}")
#                                 break
#                             # یا اگر CM پیدا نشد، اولین مقدار معتبر
#                             elif text and not details['height']:
#                                 details['height'] = text
#                     if details['height']:
#                         break
            
#             # روش جاوا اسکریپت برای استخراج قد
#             if not details['height']:
#                 height_script = """
#                 var heightDiv = document.querySelector('.measurements__height, .talentDetails__measurements .measurements__height');
#                 if (heightDiv) {
#                     var spans = heightDiv.querySelectorAll('span:not(.label)');
#                     var heights = [];
#                     for (var i = 0; i < spans.length; i++) {
#                         var text = spans[i].textContent.trim();
#                         if (text && text !== '//' && text !== 'Height') {
#                             heights.push(text);
#                         }
#                     }
#                     return heights.length > 0 ? heights.join(' // ') : null;
#                 }
#                 return null;
#                 """
#                 height_js = driver.execute_script(height_script)
#                 if height_js:
#                     details['height'] = height_js
#                     print(f"[imgmodels] 📏 Height found via JS: {height_js}")
                    
#         except Exception as e:
#             print(f"[imgmodels] ⚠️ Height extraction error: {e}")

#         # استخراج سایز کفش (Shoe)
#         try:
#             shoe_selectors = [
#                 '.measurements__shoe span:not(.label)',
#                 '.talentDetails__measurements .measurements__shoe span:not(.label)',
#                 '.measurements__shoe p span:not(.label)'
#             ]
            
#             for selector in shoe_selectors:
#                 shoe_elements = driver.find_elements(By.CSS_SELECTOR, selector)
#                 if shoe_elements:
#                     for element in shoe_elements:
#                         text = element.text.strip()
#                         if text and text != 'Shoe':
#                             details['shoe'] = text
#                             print(f"[imgmodels] 👟 Shoe size found: {text}")
#                             break
#                     if details['shoe']:
#                         break
            
#             # روش جاوا اسکریپت برای استخراج سایز کفش
#             if not details['shoe']:
#                 shoe_script = """
#                 var shoeDiv = document.querySelector('.measurements__shoe, .talentDetails__measurements .measurements__shoe');
#                 if (shoeDiv) {
#                     var spans = shoeDiv.querySelectorAll('span:not(.label)');
#                     for (var i = 0; i < spans.length; i++) {
#                         var text = spans[i].textContent.trim();
#                         if (text && text !== 'Shoe') {
#                             return text;
#                         }
#                     }
#                 }
#                 return null;
#                 """
#                 shoe_js = driver.execute_script(shoe_script)
#                 if shoe_js:
#                     details['shoe'] = shoe_js
#                     print(f"[imgmodels] 👟 Shoe size found via JS: {shoe_js}")
                    
#         except Exception as e:
#             print(f"[imgmodels] ⚠️ Shoe extraction error: {e}")

#         # گزارش نهایی
#         if details['height'] or details['shoe']:
#             print(f"[imgmodels] ✅ Model details extracted - Height: {details['height']}, Shoe: {details['shoe']}")
#         else:
#             print("[imgmodels] ⚠️ No height or shoe details found")
            
#     except Exception as e:
#         print(f"[imgmodels] ❌ Model details extraction error: {e}")
    
#     return details

# def send_person_to_db(name: str, image_urls: list, height: str = None, shoe: str = None) -> bool:
#     """ارسال اطلاعات شخص به دیتابیس از طریق API"""
#     try:
#         if not image_urls:
#             print(f"[imgmodels] ⚠️ No images to save for {name}")
#             return False

#         # استفاده از تابع send_person از uploader.py
#         success = send_person(
#             name=name,
#             resource=RESOURCE,
#             photos=image_urls,
#             gender=None,  # می‌توانید در صورت نیاز gender detection اضافه کنید
#             height=height,  # اضافه کردن قد
#             hair=None,
#             eyes=None,
#             dress=None,
#             shoe=shoe  # اضافه کردن سایز کفش
#         )

#         if success:
#             print(f"[imgmodels] ✅ Successfully sent {name} to database with {len(image_urls)} photos, height: {height}, shoe: {shoe}")
#             return True
#         else:
#             print(f"[imgmodels] ❌ Failed to send {name} to database")
#             return False

#     except Exception as e:
#         print(f"[imgmodels] ❌ Database send error for {name}: {e}")
#         return False

# def wait_for_page_load(driver, timeout=30):
#     """انتظار برای بارگذاری کامل صفحه"""
#     print("[imgmodels] 🔄 Waiting for page to load...")
    
#     try:
#         # انتظار برای بارگذاری کامل DOM
#         WebDriverWait(driver, timeout).until(
#             lambda d: d.execute_script("return document.readyState") == "complete"
#         )
        
#         # زمان اضافی برای بارگذاری محتوا
#         time.sleep(5)
        
#         print("[imgmodels] ✅ Page loaded successfully")
#         return True
        
#     except TimeoutException:
#         print("[imgmodels] ⚠️ Page load timeout")
#         return False

# def scroll_and_load_images(driver):
#     """اسکرول صفحه برای بارگذاری lazy images"""
#     print("[imgmodels] 🔄 Scrolling to load lazy images...")
    
#     try:
#         # اسکرول به بالا و پایین چندین بار
#         for _ in range(3):
#             driver.execute_script("window.scrollTo(0, 0);")
#             time.sleep(2)
#             driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#             time.sleep(3)
#             driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
#             time.sleep(2)

#         # اجبار برای trigger کردن lazy loading
#         driver.execute_script("""
#             // Force trigger all lazy loading
#             var lazyImages = document.querySelectorAll('img[loading="lazy"]');
#             lazyImages.forEach(function(img, index) {
#                 img.scrollIntoView({behavior: 'smooth', block: 'center'});
                
#                 // Trigger load events
#                 img.dispatchEvent(new Event('load'));
#                 img.dispatchEvent(new Event('appear'));
                
#                 // Force src if data-src exists
#                 if (img.dataset.src && !img.src) {
#                     img.src = img.dataset.src;
#                 }
#             });
            
#             // Trigger scroll events
#             window.dispatchEvent(new Event('scroll'));
#             window.dispatchEvent(new Event('resize'));
#         """)
        
#         time.sleep(5)
#         print("[imgmodels] ✅ Lazy images loaded")
        
#     except Exception as e:
#         print(f"[imgmodels] ⚠️ Scroll error: {e}")

# def collect_portfolio_images_improved(driver):
#     """نسخه بهبود یافته جمع‌آوری عکس‌ها"""
#     print("[imgmodels] 🎯 Starting improved portfolio collection...")
#     collected = []
#     seen = set()

#     # انتظار برای بارگذاری کامل صفحه
#     wait_for_page_load(driver, 30)
#     scroll_and_load_images(driver)

#     # جستجوی مستقیم در DOM با JavaScript
#     script = """
#     var allImages = [];
#     var seen = new Set();
    
#     function cleanUrl(url) {
#         if (!url) return '';
#         return url.split('?')[0].split('#')[0];
#     }
    
#     function isValidPortfolioImage(src) {
#         if (!src || src.length < 20) return false;
#         var lower = cleanUrl(src).toLowerCase();
        
#         // باید شامل mediaslide باشد
#         if (!lower.includes('mediaslide')) return false;
        
#         // باید شامل large باشد
#         if (!lower.includes('large-')) return false;
        
#         // نباید شامل موارد ناخواسته باشد
#         var blacklist = ['cookie', 'logo', 'icon', 'favicon', 'powered_by', 'grad'];
#         for (var i = 0; i < blacklist.length; i++) {
#             if (lower.includes(blacklist[i])) return false;
#         }
        
#         console.log('✓ Valid image found:', lower.substring(lower.length - 60));
#         return true;
#     }
    
#     console.log('=== Starting image collection ===');
    
#     // 1. جستجو در تمام تگ‌های img
#     var allImgs = document.querySelectorAll('img');
#     console.log('Found total images:', allImgs.length);
    
#     for (var i = 0; i < allImgs.length; i++) {
#         var img = allImgs[i];
#         var src = cleanUrl(img.src || img.getAttribute('src') || img.getAttribute('data-src') || '');
        
#         if (src && isValidPortfolioImage(src) && !seen.has(src)) {
#             seen.add(src);
#             allImages.push({
#                 url: src,
#                 alt: img.alt || '',
#                 source: 'img-tag-' + i
#             });
#             console.log('Added from img tag:', src.substring(src.length - 50));
#         }
#     }
    
#     // 2. جستجو در محتوای HTML
#     console.log('Searching in HTML content...');
#     var htmlContent = document.documentElement.outerHTML;
#     var patterns = [
#         /https:\/\/mediaslide-[^"'\\s>]+\/large-[^"'\\s>]+\\.(?:jpg|jpeg|png|webp)/gi,
#         /"(https:\/\/mediaslide-[^"]+\/large-[^"]+\\.(?:jpg|jpeg|png|webp))"/gi,
#         /'(https:\/\/mediaslide-[^']+\/large-[^']+\\.(?:jpg|jpeg|png|webp))'/gi
#     ];
    
#     patterns.forEach(function(pattern, index) {
#         var matches = htmlContent.match(pattern) || [];
#         console.log('Pattern', (index + 1), 'found', matches.length, 'matches');
        
#         matches.forEach(function(match) {
#             var url = match;
#             if (match.startsWith('"') || match.startsWith("'")) {
#                 url = match.slice(1, -1);
#             }
            
#             url = cleanUrl(url);
            
#             if (isValidPortfolioImage(url) && !seen.has(url)) {
#                 seen.add(url);
#                 allImages.push({
#                     url: url,
#                     source: 'html-pattern-' + (index + 1)
#                 });
#                 console.log('Added from HTML pattern:', url.substring(url.length - 50));
#             }
#         });
#     });
    
#     // 3. جستجوی خاص در carousel و portfolio sections
#     var portfolioContainers = document.querySelectorAll(
#         '.talentBanner__slide, .portfolio, .gallery, .images, [class*="image"], [class*="photo"]'
#     );
    
#     console.log('Portfolio containers found:', portfolioContainers.length);
    
#     portfolioContainers.forEach(function(container, index) {
#         var imgs = container.querySelectorAll('img');
#         imgs.forEach(function(img) {
#             var src = cleanUrl(img.src || img.getAttribute('src') || img.getAttribute('data-src') || '');
#             if (src && isValidPortfolioImage(src) && !seen.has(src)) {
#                 seen.add(src);
#                 allImages.push({
#                     url: src,
#                     source: 'portfolio-container-' + index
#                 });
#                 console.log('Added from portfolio container:', src.substring(src.length - 50));
#             }
#         });
#     });
    
#     console.log('=== Collection completed ===');
#     console.log('Total unique images collected:', allImages.length);
    
#     allImages.forEach(function(img, index) {
#         console.log((index + 1) + '.', img.url.substring(img.url.length - 60), '(from: ' + img.source + ')');
#     });
    
#     return allImages;
#     """

#     try:
#         js_result = driver.execute_script(script)
#         print(f"[imgmodels] 📊 JavaScript found {len(js_result)} images")

#         for img_data in js_result:
#             url = img_data.get('url', '')
#             source = img_data.get('source', 'unknown')
#             if url and url not in seen:
#                 seen.add(url)
#                 collected.append(url)
#                 print(f"[imgmodels] ✅ Collected: ...{url[-60:]} (from: {source})")

#     except Exception as e:
#         print(f"[imgmodels] ❌ JavaScript error: {e}")

#     # Python regex fallback اگر JavaScript کار نکرد
#     if len(collected) == 0:
#         print("[imgmodels] 🔄 Using Python regex fallback...")
        
#         try:
#             page_source = driver.page_source
            
#             patterns = [
#                 r'https://mediaslide-[^"\'>\s]+/large-[^"\'>\s]+\.(?:jpg|jpeg|png|webp)',
#                 r'"(https://mediaslide-[^"]+/large-[^"]+\.(?:jpg|jpeg|png|webp))"',
#                 r"'(https://mediaslide-[^']+/large-[^']+\.(?:jpg|jpeg|png|webp))'"
#             ]
            
#             for i, pattern in enumerate(patterns, 1):
#                 urls = re.findall(pattern, page_source, re.IGNORECASE)
#                 print(f"[imgmodels] 📝 Python pattern {i} found {len(urls)} URLs")
                
#                 for url in urls:
#                     if isinstance(url, tuple):
#                         url = url[0]
                    
#                     if url and 'mediaslide' in url.lower() and 'large-' in url.lower():
#                         # فیلتر نهایی
#                         lower_url = url.lower()
#                         if not any(bad in lower_url for bad in ['cookie', 'logo', 'icon', 'grad', 'powered_by', 'favicon']):
#                             if url not in seen:
#                                 seen.add(url)
#                                 collected.append(url)
#                                 print(f"[imgmodels] ✅ Python REGEX collected: ...{url[-60:]}")
                                
#         except Exception as e:
#             print(f"[imgmodels] ❌ Python REGEX error: {e}")

#     print(f"[imgmodels] 🎯 Total collected: {len(collected)} unique portfolio images")
#     return collected

# def determine_gender_from_url(profile_url: str) -> str:
#     """تشخیص جنسیت از URL پروفایل"""
#     if 'male' in profile_url.lower():
#         return 'male'
#     elif 'female' in profile_url.lower():
#         return 'female'
#     elif 'non-binary' in profile_url.lower():
#         return 'non-binary'
#     else:
#         return None

# def run_imgmodels():
#     imm = Scraping(url)

#     total_processed = 0
#     total_saved = 0
#     total_images_collected = 0

#     for idx, category_url in enumerate(category_urls):
#         category_name = ['Model', 'Talent', 'Creative', 'Athlete'][idx]
#         print(f"\n[imgmodels] === Processing category: {category_name} ===")
        
#         # مستقیماً به URL category برو
#         imm.driver.get(category_url)
#         time.sleep(8)

#         # یافتن المان‌های موجود
#         possible_selectors = [
#             ".directoryGrid__item img",
#             "div.directoryGrid__item img",
#             ".directoryGrid__imageWrapper img",
#             ".directoryGrid img",
#             "img[alt]"
#         ]
#         items = []
#         for selector in possible_selectors:
#             items = imm.take_all_items(selector)
#             if items:
#                 print(f"[imgmodels] found images by: {selector} ({len(items)})")
#                 break
#         if not items:
#             print(f"[imgmodels] no images found in {category_name}")
#             continue

#         print(f"[imgmodels] 📊 Processing {len(items)} people...")

#         items_to_process = items
#         print(f"[imgmodels] 🧪 Testing with first {len(items_to_process)} people")

#         for idx, img in enumerate(items_to_process, start=1):
#             try:
#                 total_processed += 1
#                 print(f"\n[imgmodels] --- Processing person {idx}/{len(items_to_process)} (Total: {total_processed}) ---")

#                 # اسکرول به تصویر
#                 imm.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", img)
#                 time.sleep(1.5)

#                 # استخراج اطلاعات
#                 image_url = img.get_attribute("src")
#                 alt_text = img.get_attribute("alt")

#                 if not image_url or not alt_text or alt_text.strip() == "":
#                     print("[imgmodels] ⚠️ Skipping: No image URL or alt text")
#                     continue
                    
#                 if image_url.startswith("data:image"):
#                     print("[imgmodels] ⚠️ Skipping: Data URL image")
#                     continue

#                 # استخراج نام واقعی
#                 actual_name = extract_actual_name(alt_text)
#                 profile_url = build_profile_url(actual_name)
                
#                 print(f"[imgmodels] 👤 Name: {actual_name}")
#                 print(f"[imgmodels] 🔗 URL: {profile_url}")

#                 # باز کردن پروفایل در تب جدید
#                 main_window = imm.driver.current_window_handle
#                 imm.driver.execute_script("window.open('');")
#                 imm.driver.switch_to.window(imm.driver.window_handles[1])
                
#                 try:
#                     imm.driver.get(profile_url)
                    
#                     # جمع‌آوری تصاویر
#                     collected = collect_portfolio_images_improved(imm.driver)
                    
#                     # استخراج جزئیات مدل (قد و سایز کفش)
#                     model_details = extract_model_details(imm.driver)
                    
#                     print(f"[imgmodels] 📸 {actual_name}: {len(collected)} portfolio images")
#                     print(f"[imgmodels] 📏 {actual_name}: Height={model_details['height']}, Shoe={model_details['shoe']}")
#                     total_images_collected += len(collected)
                    
#                     if len(collected) > 0:
#                         # ارسال به دیتابیس با اطلاعات اضافی
#                         if send_person_to_db(actual_name, collected, model_details['height'], model_details['shoe']):
#                             total_saved += 1
#                             print(f"[imgmodels] ✅ SUCCESS: {actual_name} - sent {len(collected)} images to database with details")
#                         else:
#                             print(f"[imgmodels] ❌ Database send failed for {actual_name}")
#                     else:
#                         print(f"[imgmodels] ⚠️ No portfolio images found for {actual_name}")
                        
#                 except Exception as e:
#                     print(f"[imgmodels] ❌ Profile processing error: {e}")
                
#                 # بستن تب و بازگشت
#                 print("[imgmodels] 🔄 Returning to main window...")
#                 imm.driver.close()
#                 imm.driver.switch_to.window(main_window)
#                 time.sleep(2)

#             except Exception as e:
#                 print(f"[imgmodels] ❌ Error @ person {idx}: {e}")
                
#                 # تلاش برای بازگشت به تب اصلی
#                 try:
#                     current_handles = imm.driver.window_handles
#                     if len(current_handles) > 1:
#                         imm.driver.close()
#                     imm.driver.switch_to.window(current_handles[0])
#                 except Exception as recovery_error:
#                     print(f"[imgmodels] ❌ Recovery error: {recovery_error}")
#                     # بازگشت به صفحه اصلی
#                     imm.driver.get(url)
#                     time.sleep(8)
#                     imm.click(category_url)
#                     time.sleep(5)
#                 continue

#     print(f"\n[imgmodels] === FINAL SUCCESS REPORT ===")
#     print(f"[imgmodels] ✅ People processed: {total_processed}")
#     print(f"[imgmodels] ✅ People sent to database successfully: {total_saved}")
#     print(f"[imgmodels] ✅ Total portfolio images collected: {total_images_collected}")
#     if total_saved > 0:
#         print(f"[imgmodels] ✅ Average images per person: {total_images_collected/total_saved:.1f}")
#     if total_processed > 0:
#         print(f"[imgmodels] ✅ Success rate: {(total_saved/total_processed)*100:.1f}%")

#     imm.close()

# if __name__ == "__main__":
#     run_imgmodels()
import os
import time
import json
import urllib.parse
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from scrapingClass import Scraping
from uploader import send_person  # Import the uploader function

TIME_WAIT = 20
RESOURCE = "imgmodels.com"

# نقطه شروع (اختیاری؛ فقط برای ساخت درایور/لود اولیه)
url = 'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=london'

list_title = [
    'a.directory__talentCategoryOption:nth-child(1)',  # Model
    'a.directory__talentCategoryOption:nth-child(2)',  # Talent
    'a.directory__talentCategoryOption:nth-child(3)',  # Creative
    'a.directory__talentCategoryOption:nth-child(4)'   # Athlete
]

category_urls = [
    # London
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=london',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=london',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=london',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=london',

    # Los Angeles
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=los-angeles',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=los-angeles',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=los-angeles',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=los-angeles',

    # New York
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=new-york',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=new-york',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=new-york',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=new-york',

    # Paris
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=paris',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=paris',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=paris',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=paris',

    # Sydney
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=sydney',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=sydney',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=sydney',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=sydney',

    # Milan
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=4&territory=milan',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=5&territory=milan',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=6&territory=milan',
    'https://imgmodels.com/directory/?view=grid&sort=az&gender=any&category=7&territory=milan',
]

def extract_actual_name(alt_text: str) -> str:
    """استخراج نام واقعی از alt text"""
    if alt_text.startswith("Portrait of "):
        return alt_text[12:].strip()  # حذف "Portrait of "
    return alt_text.strip()

def format_name_for_url(name: str) -> str:
    """تبدیل نام به فرمت URL"""
    clean_name = re.sub(r'[^a-zA-Z0-9\s-]', '', name)
    return clean_name.lower().replace(" ", "-")

def get_territory_from_url(u: str) -> str:
    """خروجی: مقدار پارامتر territory از category_url (مثل milan/london/...)"""
    try:
        parsed = urllib.parse.urlparse(u)
        qs = urllib.parse.parse_qs(parsed.query)
        territory = (qs.get('territory') or ['']).pop().strip()
        return territory or 'milan'  # فِل‌بک محافظه‌کارانه
    except Exception:
        return 'milan'

def build_profile_url(name: str, territory: str) -> str:
    """ساخت URL صحیح پروفایل به‌صورت داینامیک (بر اساس territory)"""
    slug = format_name_for_url(name)
    return f"https://imgmodels.com/directory/{territory}/{slug}/"

def extract_model_details(driver):
    """استخراج جزئیات مدل شامل قد و سایز کفش"""
    details = {
        'height': None,
        'shoe': None
    }
    try:
        print("[imgmodels] 📏 Extracting model details (height, shoe)...")
        try:
            height_selectors = [
                '.measurements__height span:not(.label)',
                '.talentDetails__measurements .measurements__height span:not(.label)',
                '.measurements__height p span:not(.label)'
            ]
            for selector in height_selectors:
                height_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if height_elements:
                    for element in height_elements:
                        text = element.text.strip()
                        if text and text not in ['Height', '//']:
                            if 'CM' in text.upper() or 'cm' in text.lower():
                                details['height'] = text
                                print(f"[imgmodels] 📏 Height found: {text}")
                                break
                            elif text and not details['height']:
                                details['height'] = text
                    if details['height']:
                        break
            if not details['height']:
                height_script = """
                var heightDiv = document.querySelector('.measurements__height, .talentDetails__measurements .measurements__height');
                if (heightDiv) {
                    var spans = heightDiv.querySelectorAll('span:not(.label)');
                    var heights = [];
                    for (var i = 0; i < spans.length; i++) {
                        var text = spans[i].textContent.trim();
                        if (text && text !== '//' && text !== 'Height') {
                            heights.push(text);
                        }
                    }
                    return heights.length > 0 ? heights.join(' // ') : null;
                }
                return null;
                """
                height_js = driver.execute_script(height_script)
                if height_js:
                    details['height'] = height_js
                    print(f"[imgmodels] 📏 Height found via JS: {height_js}")
        except Exception as e:
            print(f"[imgmodels] ⚠️ Height extraction error: {e}")

        try:
            shoe_selectors = [
                '.measurements__shoe span:not(.label)',
                '.talentDetails__measurements .measurements__shoe span:not(.label)',
                '.measurements__shoe p span:not(.label)'
            ]
            for selector in shoe_selectors:
                shoe_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if shoe_elements:
                    for element in shoe_elements:
                        text = element.text.strip()
                        if text and text != 'Shoe':
                            details['shoe'] = text
                            print(f"[imgmodels] 👟 Shoe size found: {text}")
                            break
                    if details['shoe']:
                        break
            if not details['shoe']:
                shoe_script = """
                var shoeDiv = document.querySelector('.measurements__shoe, .talentDetails__measurements .measurements__shoe');
                if (shoeDiv) {
                    var spans = shoeDiv.querySelectorAll('span:not(.label)');
                    for (var i = 0; i < spans.length; i++) {
                        var text = spans[i].textContent.trim();
                        if (text && text !== 'Shoe') {
                            return text;
                        }
                    }
                }
                return null;
                """
                shoe_js = driver.execute_script(shoe_script)
                if shoe_js:
                    details['shoe'] = shoe_js
                    print(f"[imgmodels] 👟 Shoe size found via JS: {shoe_js}")
        except Exception as e:
            print(f"[imgmodels] ⚠️ Shoe extraction error: {e}")

        if details['height'] or details['shoe']:
            print(f"[imgmodels] ✅ Model details extracted - Height: {details['height']}, Shoe: {details['shoe']}")
        else:
            print("[imgmodels] ⚠️ No height or shoe details found")
    except Exception as e:
        print(f"[imgmodels] ❌ Model details extraction error: {e}")
    return details

def send_person_to_db(name: str, image_urls: list, height: str = None, shoe: str = None) -> bool:
    """ارسال اطلاعات شخص به دیتابیس از طریق API"""
    try:
        if not image_urls:
            print(f"[imgmodels] ⚠️ No images to save for {name}")
            return False
        success = send_person(
            name=name,
            resource=RESOURCE,
            photos=image_urls,
            gender=None,
            height=height,
            hair=None,
            eyes=None,
            dress=None,
            shoe=shoe
        )
        if success:
            print(f"[imgmodels] ✅ Successfully sent {name} to database with {len(image_urls)} photos, height: {height}, shoe: {shoe}")
            return True
        else:
            print(f"[imgmodels] ❌ Failed to send {name} to database")
            return False
    except Exception as e:
        print(f"[imgmodels] ❌ Database send error for {name}: {e}")
        return False

def wait_for_page_load(driver, timeout=30):
    """انتظار برای بارگذاری کامل صفحه"""
    print("[imgmodels] 🔄 Waiting for page to load...")
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        time.sleep(5)
        print("[imgmodels] ✅ Page loaded successfully")
        return True
    except TimeoutException:
        print("[imgmodels] ⚠️ Page load timeout")
        return False

def scroll_and_load_images(driver):
    """اسکرول صفحه برای بارگذاری lazy images"""
    print("[imgmodels] 🔄 Scrolling to load lazy images...")
    try:
        for _ in range(3):
            driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(2)
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
            time.sleep(2)
        driver.execute_script("""
            var lazyImages = document.querySelectorAll('img[loading="lazy"]');
            lazyImages.forEach(function(img, index) {
                img.scrollIntoView({behavior: 'smooth', block: 'center'});
                img.dispatchEvent(new Event('load'));
                img.dispatchEvent(new Event('appear'));
                if (img.dataset.src && !img.src) {
                    img.src = img.dataset.src;
                }
            });
            window.dispatchEvent(new Event('scroll'));
            window.dispatchEvent(new Event('resize'));
        """)
        time.sleep(5)
        print("[imgmodels] ✅ Lazy images loaded")
    except Exception as e:
        print(f"[imgmodels] ⚠️ Scroll error: {e}")

def collect_portfolio_images_improved(driver):
    """نسخه بهبود یافته جمع‌آوری عکس‌ها"""
    print("[imgmodels] 🎯 Starting improved portfolio collection...")
    collected = []
    seen = set()
    wait_for_page_load(driver, 30)
    scroll_and_load_images(driver)
    script = """
    var allImages = [];
    var seen = new Set();
    function cleanUrl(url) {
        if (!url) return '';
        return url.split('?')[0].split('#')[0];
    }
    function isValidPortfolioImage(src) {
        if (!src || src.length < 20) return false;
        var lower = cleanUrl(src).toLowerCase();
        if (!lower.includes('mediaslide')) return false;
        if (!lower.includes('large-')) return false;
        var blacklist = ['cookie', 'logo', 'icon', 'favicon', 'powered_by', 'grad'];
        for (var i = 0; i < blacklist.length; i++) {
            if (lower.includes(blacklist[i])) return false;
        }
        return true;
    }
    var allImgs = document.querySelectorAll('img');
    for (var i = 0; i < allImgs.length; i++) {
        var img = allImgs[i];
        var src = cleanUrl(img.src || img.getAttribute('src') || img.getAttribute('data-src') || '');
        if (src && isValidPortfolioImage(src) && !seen.has(src)) {
            seen.add(src);
            allImages.push({ url: src, alt: img.alt || '', source: 'img-tag-' + i });
        }
    }
    var htmlContent = document.documentElement.outerHTML;
    var patterns = [
        /https:\\/\\/mediaslide-[^"'\\s>]+\\/large-[^"'\\s>]+\\.(?:jpg|jpeg|png|webp)/gi,
        /"(https:\\/\\/mediaslide-[^"]+\\/large-[^"]+\\.(?:jpg|jpeg|png|webp))"/gi,
        /'(https:\\/\\/mediaslide-[^']+\\/large-[^']+\\.(?:jpg|jpeg|png|webp))'/gi
    ];
    patterns.forEach(function(pattern, index) {
        var matches = htmlContent.match(pattern) || [];
        matches.forEach(function(match) {
            var url = match;
            if (match.startsWith('"') || match.startsWith("'")) {
                url = match.slice(1, -1);
            }
            url = cleanUrl(url);
            if (isValidPortfolioImage(url) && !seen.has(url)) {
                seen.add(url);
                allImages.push({ url: url, source: 'html-pattern-' + (index + 1) });
            }
        });
    });
    var portfolioContainers = document.querySelectorAll(
        '.talentBanner__slide, .portfolio, .gallery, .images, [class*="image"], [class*="photo"]'
    );
    portfolioContainers.forEach(function(container, index) {
        var imgs = container.querySelectorAll('img');
        imgs.forEach(function(img) {
            var src = cleanUrl(img.src || img.getAttribute('src') || img.getAttribute('data-src') || '');
            if (src && isValidPortfolioImage(src) && !seen.has(src)) {
                seen.add(src);
                allImages.push({ url: src, source: 'portfolio-container-' + index });
            }
        });
    });
    return allImages;
    """
    try:
        js_result = driver.execute_script(script)
        print(f"[imgmodels] 📊 JavaScript found {len(js_result)} images")
        for img_data in js_result:
            u = img_data.get('url', '')
            source = img_data.get('source', 'unknown')
            if u and u not in seen:
                seen.add(u)
                collected.append(u)
                print(f"[imgmodels] ✅ Collected: ...{u[-60:]} (from: {source})")
    except Exception as e:
        print(f"[imgmodels] ❌ JavaScript error: {e}")
    if len(collected) == 0:
        print("[imgmodels] 🔄 Using Python regex fallback...")
        try:
            page_source = driver.page_source
            patterns = [
                r'https://mediaslide-[^"\'>\s]+/large-[^"\'>\s]+\.(?:jpg|jpeg|png|webp)',
                r'"(https://mediaslide-[^"]+/large-[^"]+\.(?:jpg|jpeg|png|webp))"',
                r"'(https://mediaslide-[^']+/large-[^']+\.(?:jpg|jpeg|png|webp))'"
            ]
            for i, pattern in enumerate(patterns, 1):
                urls = re.findall(pattern, page_source, re.IGNORECASE)
                print(f"[imgmodels] 📝 Python pattern {i} found {len(urls)} URLs")
                for u in urls:
                    if isinstance(u, tuple):
                        u = u[0]
                    if u and 'mediaslide' in u.lower() and 'large-' in u.lower():
                        lower_url = u.lower()
                        if not any(bad in lower_url for bad in ['cookie', 'logo', 'icon', 'grad', 'powered_by', 'favicon']):
                            if u not in seen:
                                seen.add(u)
                                collected.append(u)
                                print(f"[imgmodels] ✅ Python REGEX collected: ...{u[-60:]}")
        except Exception as e:
            print(f"[imgmodels] ❌ Python REGEX error: {e}")
    print(f"[imgmodels] 🎯 Total collected: {len(collected)} unique portfolio images")
    return collected

def determine_gender_from_url(profile_url: str) -> str:
    """تشخیص جنسیت از URL پروفایل"""
    if 'male' in profile_url.lower():
        return 'male'
    elif 'female' in profile_url.lower():
        return 'female'
    elif 'non-binary' in profile_url.lower():
        return 'non-binary'
    else:
        return None

def run_imgmodels():
    imm = Scraping(url)

    total_processed = 0
    total_saved = 0
    total_images_collected = 0

    for idx, category_url in enumerate(category_urls):
        category_name = ['Model', 'Talent', 'Creative', 'Athlete'][idx % 4]  # اصلاح: idx % 4
        territory = get_territory_from_url(category_url)
        print(f"\n[imgmodels] === Processing category: {category_name} | territory: {territory} ===")
        print(f"[imgmodels] 🔗 Listing URL: {category_url}")

        # مستقیماً به URL category برو
        imm.driver.get(category_url)
        time.sleep(8)

        # یافتن المان‌های موجود
        possible_selectors = [
            ".directoryGrid__item img",
            "div.directoryGrid__item img",
            ".directoryGrid__imageWrapper img",
            ".directoryGrid img",
            "img[alt]"
        ]
        items = []
        for selector in possible_selectors:
            items = imm.take_all_items(selector)
            if items:
                print(f"[imgmodels] found images by: {selector} ({len(items)})")
                break
        if not items:
            print(f"[imgmodels] no images found in {category_name} ({territory})")
            continue

        print(f"[imgmodels] 📊 Processing {len(items)} people...")
        items_to_process = items
        print(f"[imgmodels] 🧪 Testing with first {len(items_to_process)} people")

        for pidx, img in enumerate(items_to_process, start=1):
            try:
                total_processed += 1
                print(f"\n[imgmodels] --- Processing person {pidx}/{len(items_to_process)} (Total: {total_processed}) ---")

                # اسکرول به تصویر
                imm.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", img)
                time.sleep(1.5)

                # استخراج اطلاعات
                image_url = img.get_attribute("src")
                alt_text = img.get_attribute("alt")

                if not image_url or not alt_text or alt_text.strip() == "":
                    print("[imgmodels] ⚠️ Skipping: No image URL or alt text")
                    continue

                if image_url.startswith("data:image"):
                    print("[imgmodels] ⚠️ Skipping: Data URL image")
                    continue

                actual_name = extract_actual_name(alt_text)
                profile_url = build_profile_url(actual_name, territory)  # ✅ حالا داینامیک بر اساس territory

                print(f"[imgmodels] 👤 Name: {actual_name}")
                print(f"[imgmodels] 🔗 Profile URL: {profile_url}")

                # باز کردن پروفایل در تب جدید
                main_window = imm.driver.current_window_handle
                imm.driver.execute_script("window.open('');")
                imm.driver.switch_to.window(imm.driver.window_handles[1])

                try:
                    imm.driver.get(profile_url)

                    # جمع‌آوری تصاویر
                    collected = collect_portfolio_images_improved(imm.driver)

                    # استخراج جزئیات مدل (قد و سایز کفش)
                    model_details = extract_model_details(imm.driver)

                    print(f"[imgmodels] 📸 {actual_name}: {len(collected)} portfolio images")
                    print(f"[imgmodels] 📏 {actual_name}: Height={model_details['height']}, Shoe={model_details['shoe']}")
                    total_images_collected += len(collected)

                    if len(collected) > 0:
                        if send_person_to_db(actual_name, collected, model_details['height'], model_details['shoe']):
                            total_saved += 1
                            print(f"[imgmodels] ✅ SUCCESS: {actual_name} - sent {len(collected)} images to database with details")
                        else:
                            print(f"[imgmodels] ❌ Database send failed for {actual_name}")
                    else:
                        print(f"[imgmodels] ⚠️ No portfolio images found for {actual_name}")

                except Exception as e:
                    print(f"[imgmodels] ❌ Profile processing error: {e}")

                # بستن تب و بازگشت
                print("[imgmodels] 🔄 Returning to main window...")
                imm.driver.close()
                imm.driver.switch_to.window(main_window)
                time.sleep(2)

            except Exception as e:
                print(f"[imgmodels] ❌ Error @ person {pidx}: {e}")
                try:
                    current_handles = imm.driver.window_handles
                    if len(current_handles) > 1:
                        imm.driver.close()
                    imm.driver.switch_to.window(current_handles[0])
                except Exception as recovery_error:
                    print(f"[imgmodels] ❌ Recovery error: {recovery_error}")
                    # بازگشت به صفحه اصلی
                    imm.driver.get(url)
                    time.sleep(8)
                    imm.click(category_url)
                    time.sleep(5)
                continue

    print(f"\n[imgmodels] === FINAL SUCCESS REPORT ===")
    print(f"[imgmodels] ✅ People processed: {total_processed}")
    print(f"[imgmodels] ✅ People sent to database successfully: {total_saved}")
    print(f"[imgmodels] ✅ Total portfolio images collected: {total_images_collected}")
    if total_saved > 0:
        print(f"[imgmodels] ✅ Average images per person: {total_images_collected/total_saved:.1f}")
    if total_processed > 0:
        print(f"[imgmodels] ✅ Success rate: {(total_saved/total_processed)*100:.1f}%")

    imm.close()

if __name__ == "__main__":
    run_imgmodels()
