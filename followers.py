import time
import random
import json
import os
from selenium import webdriver
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

load_dotenv()
USERNAME = os.getenv("TWITTER_USERNAME")

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")

def human_delay(min_s=1, max_s=2):
    time.sleep(random.uniform(min_s, max_s))

def setup_driver():
    options = uc.ChromeOptions()
    chrome_profile = os.path.expanduser("~") + r"\AppData\Local\Google\Chrome\User Data"
    options.add_argument(f"--user-data-dir={chrome_profile}")
    options.add_argument("--profile-directory=Default")
    driver = uc.Chrome(options=options, use_subprocess=True)
    return driver

def login(driver):
    driver.get("https://x.com/home")
    human_delay(4, 6)
    
    # Verify actually logged in
    if "login" in driver.current_url or "i/flow" in driver.current_url:
        raise Exception("Not logged in! Open Chrome normally, log into X, then re-run.")
    
    log(f"✅ Logged in! URL: {driver.current_url}")

def is_real_user_card(card, page_type):
    """
    Real followers have 'Follows you' badge.
    Real following have 'Following' button.
    Suggestions have only 'Follow' button — skip them.
    """
    card_text = card.text.lower()
    card_html = card.get_attribute("innerHTML").lower()

    if page_type == "followers":
        # Real follower MUST have 'follows you' label
        return "follows you" in card_text
    
    elif page_type == "following":
        # Real following MUST have 'following' button
        return "following" in card_text and "follows you" not in card_text

def get_username_from_card(card):
    """Extract username from card using JavaScript"""
    try:
        href = card.find_element(By.CSS_SELECTOR, 'a[role="link"]').get_attribute("href")
        return href.rstrip("/").split("/")[-1].lower()
    except:
        try:
            # Fallback: find first profile-like link
            links = card.find_elements(By.TAG_NAME, "a")
            for link in links:
                href = link.get_attribute("href") or ""
                if "x.com/" in href and "/status" not in href:
                    return href.rstrip("/").split("/")[-1].lower()
        except:
            pass
    return None

def get_following_set(driver):
    log("📋 Loading Following list...")
    driver.get(f"https://x.com/{USERNAME}/following")
    human_delay(4, 6)

    following = set()
    last_size = -1

    for scroll in range(10):
        cards = driver.find_elements(By.CSS_SELECTOR, '[data-testid="UserCell"]')
        log(f"  Scroll {scroll+1}: {len(cards)} cards total")

        for card in cards:
            if not is_real_user_card(card, "following"):
                log(f"  ⏭️ Skipping suggestion: {card.text[:30]}")
                continue
            username = get_username_from_card(card)
            if username:
                following.add(username)
                log(f"  📌 Following: @{username}")

        if len(following) == last_size:
            break
        last_size = len(following)

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        human_delay(2, 3)

    log(f"✅ You follow: {following}")
    return following

def remove_non_mutual_followers(driver, following_set):
    log("🔍 Loading Followers list...")
    driver.get(f"https://x.com/{USERNAME}/followers")
    human_delay(4, 6)

    removed = 0
    processed = set()

    for scroll in range(10):
        cards = driver.find_elements(By.CSS_SELECTOR, '[data-testid="UserCell"]')
        log(f"  Scroll {scroll+1}: {len(cards)} cards total")

        for card in cards:
            # ← KEY FIX: skip if not a real follower
            if not is_real_user_card(card, "followers"):
                log(f"  ⏭️ Skipping suggestion: {card.text[:30]}")
                continue

            username = get_username_from_card(card)
            if not username or username in processed:
                continue
            processed.add(username)

            log(f"  👤 Follower: @{username}")

            if username in following_set:
                log(f"  💚 Mutual - keeping")
                continue

            log(f"  🗑️ Not mutual - removing @{username}")

            try:
                more_btn = card.find_element(By.CSS_SELECTOR, '[aria-label="More"]')
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", more_btn)
                human_delay(1, 2)
                driver.execute_script("arguments[0].click();", more_btn)
                human_delay(2, 3)

                WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//span[contains(text(),'Remove this follower')]"))
                ).click()
                human_delay(1, 2)

                WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="confirmationSheetConfirm"]'))
                ).click()

                removed += 1
                log(f"  ✅ REMOVED @{username} ({removed} total)")
                human_delay(4, 6)

            except Exception as e:
                log(f"  ⚠️ Failed: {str(e)[:50]}")

        if not any(is_real_user_card(c, "followers") for c in cards):
            log("No more real followers found.")
            break

        driver.execute_script("window.scrollBy(0, 800);")
        human_delay(2, 3)

    log(f"🎉 DONE! Removed {removed} | Processed {len(processed)}")

def main():
    driver = setup_driver()
    try:
        login(driver)
        following = get_following_set(driver)
        remove_non_mutual_followers(driver, following)
        input("Done! Press Enter to close...")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
