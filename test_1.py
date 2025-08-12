import os
import time
import pandas as pd
from tkinter import Tk, filedialog, simpledialog
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ----------------- CONFIG -----------------
PHONE_COLUMN = "phone numbers"
WAIT_TIME = 30
CHROME_PROFILE_DIR = "./chrome_profile"

XPATHS = {
    "GROUP_SEARCH_INPUT_XPATH": "//div[@contenteditable='true'][@data-tab='3']",
    "GROUP_IN_LIST_XPATH_TEMPLATE": "//span[@title='{group_name}']",
    "GROUP_MENU_BUTTON_XPATH": "//header//div[contains(@aria-label,'Chat header') or @role='button']",
    "ADD_PARTICIPANT_BUTTON_XPATH": "//div[@role='button' and .//div[contains(text(), 'Add member')]]",
    "PARTICIPANT_SEARCH_INPUT_XPATH": "//div[@contenteditable='true'][@data-tab='3']",
     # Updated checkbox XPath
    "PARTICIPANT_CHECKBOX_FULL_XPATH": "//div[@role='checkbox']//span[@title and @dir='auto']",
    "PARTICIPANT_NAME_SPAN": "//span[@title='{display}' and contains(@class, 'x1iyjqo2')]",
    "ADD_CONFIRM_BUTTON_XPATH": "//div[@role='button'][.//span[@aria-label='Confirm']]",
    "ADD_MEMBER_BUTTON_XPATH": "//button[.//div[normalize-space()='Add member']]",
    "INVITE_LINK_XPATH": "//button[.//div[contains(text(), 'Invite to group')]]",
    "NEXT_BUTTON_XPATH": '//div[@role="button" and @aria-label="Next"]',
}

# ----------------- FILE & GROUP SELECTION -----------------
def select_excel_and_group():
    Tk().withdraw()
    excel_file = filedialog.askopenfilename(
        title="Select Excel File",
        filetypes=[("Excel Files", "*.xlsx *.xls *.csv")],
    )
    if not excel_file:
        raise FileNotFoundError("No file selected.")
    group_name = simpledialog.askstring("Group Name", "Enter the WhatsApp group name:")
    if not group_name:
        raise ValueError("No group name entered.")
    return excel_file, group_name

# ----------------- UTILS -----------------
def read_numbers_from_excel(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    df = pd.read_excel(file_path)
    if PHONE_COLUMN not in df.columns:
        raise ValueError(f"Excel file must have a column named '{PHONE_COLUMN}'")
    numbers = df[PHONE_COLUMN].dropna().astype(str).str.strip().tolist()
    cleaned = []
    for n in numbers:
        cleaned_n = "".join(ch for ch in n if ch.isdigit())
        if cleaned_n:
            cleaned.append(cleaned_n)
    print(f"Numbers found: {cleaned}")
    print(f"Total numbers: {len(cleaned)}")
    return cleaned

def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--user-data-dir=./chrome_profile")
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--remote-debugging-port=9222')
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

# ----------------- WHATSAPP ACTIONS -----------------
def open_whatsapp(driver):
    driver.get("https://web.whatsapp.com/")
    print("Opening WhatsApp Web...")
    WebDriverWait(driver, WAIT_TIME).until(
        EC.presence_of_element_located((By.XPATH, XPATHS["GROUP_SEARCH_INPUT_XPATH"]))
    )
    print("WhatsApp Web ready.")

def find_and_open_group(driver, group_name):
    print(f"Searching for group: {group_name}")
    search_input = WebDriverWait(driver, WAIT_TIME).until(
        EC.element_to_be_clickable((By.XPATH, XPATHS["GROUP_SEARCH_INPUT_XPATH"]))
    )
    search_input.click()
    time.sleep(0.3)
    search_input.send_keys(Keys.CONTROL + "a")
    search_input.send_keys(Keys.DELETE)
    search_input.send_keys(group_name)
    time.sleep(1.5)
    group_xpath = XPATHS["GROUP_IN_LIST_XPATH_TEMPLATE"].format(group_name=group_name)
    group_elem = WebDriverWait(driver, WAIT_TIME).until(
        EC.element_to_be_clickable((By.XPATH, group_xpath))
    )
    group_elem.click()
    print(f"Opened group: {group_name}")

def open_group_info(driver):
    header = WebDriverWait(driver, WAIT_TIME).until(
        EC.element_to_be_clickable((By.XPATH, XPATHS["GROUP_MENU_BUTTON_XPATH"]))
    )
    header.click()
    print("Opened group info panel.")

def add_numbers_to_group(driver, numbers):
    results = {"added": [], "invited": [], "failed": []}
    for num in numbers:
        try:
            # Click the "Add Participant" button
            add_btn = WebDriverWait(driver, WAIT_TIME).until(
                EC.element_to_be_clickable((By.XPATH, XPATHS["ADD_PARTICIPANT_BUTTON_XPATH"]))
            )
            add_btn.click()
            time.sleep(0.8)

            # Search for the participant by number
            search_input = WebDriverWait(driver, WAIT_TIME).until(
                EC.presence_of_element_located((By.XPATH, XPATHS["PARTICIPANT_SEARCH_INPUT_XPATH"]))
            )
            search_input.click()
            search_input.send_keys(Keys.CONTROL + "a")
            search_input.send_keys(Keys.DELETE)
            search_input.send_keys(num)
            time.sleep(2)

            # Select the checkbox for this participant
            checkbox = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, XPATHS["PARTICIPANT_CHECKBOX_FULL_XPATH"]))
            )
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", checkbox)
            WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, XPATHS["PARTICIPANT_CHECKBOX_FULL_XPATH"]))
            )
            driver.execute_script("arguments[0].click();", checkbox)
            print(f"✓ Selected: {num}")

            # Confirm adding this participant
            confirm_btn = WebDriverWait(driver, WAIT_TIME).until(
                EC.element_to_be_clickable((By.XPATH, XPATHS["ADD_CONFIRM_BUTTON_XPATH"]))
            )
            confirm_btn.click()
            time.sleep(1)

            # Click the "Add Member" button
            add_member_btn = WebDriverWait(driver, WAIT_TIME).until(
                EC.element_to_be_clickable((By.XPATH, XPATHS["ADD_MEMBER_BUTTON_XPATH"]))
            )
            add_member_btn.click()
            time.sleep(1)

            # Check for 'Invite to group' option
            try:
                invite_btn = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, XPATHS["INVITE_LINK_XPATH"]))
                )
                invite_btn.click()
                print(f"📩 Invitation link sent for: {num}")
                time.sleep(1)
                # Log invited number and skip sending next
                results["invited"].append(num)
                send_btn = WebDriverWait(driver, WAIT_TIME).until(
                EC.element_to_be_clickable((By.XPATH, XPATHS["NEXT_BUTTON_XPATH"]))
                )
                send_btn.click()
                continue
            except:
                # No invite link, direct add is already done
                print(f"✓ Added: {num}")
                results["added"].append(num)
                continue

            # If no invite, click the "Next" (send) button to finish adding
            
            print(f"✓ Added: {num}")
            time.sleep(1)

            results["added"].append(num)
        except Exception as e:
            print(f"❌ Could not add {num}: {e}")
            results["failed"].append((num, str(e)))
            # Attempt to close any open dialog (return to main screen)
            try:
                driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            except:
                pass

    return results


# ----------------- MAIN -----------------
def main():
    excel_file, group_name = select_excel_and_group()
    numbers = read_numbers_from_excel(excel_file)
    driver = setup_driver()
    try:
        open_whatsapp(driver)
        find_and_open_group(driver, group_name)
        open_group_info(driver)
        results = add_numbers_to_group(driver, numbers)
        print("Finished.")
        print("Added:", results["added"])
        print("Failed:", results["failed"])
    finally:
        print("Closing browser in 5 seconds...")
        time.sleep(5)
        driver.quit()

if __name__ == "__main__":
    main()
