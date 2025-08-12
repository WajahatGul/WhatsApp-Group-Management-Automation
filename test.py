import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ---------- CONFIGURATION ----------
EXCEL_FILE = "hello.xlsx"  # Change if needed
WAIT_TIME = 40  # Seconds to wait for WhatsApp Web to load

# ---------- READ EXCEL ----------
def read_numbers_from_excel(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    df = pd.read_excel(file_path)
    if "phone numbers" not in df.columns:
        raise ValueError("Excel file must have a column named 'phone numbers'")

    numbers = df["phone numbers"].dropna().astype(str).tolist()
    print(f"numbers found: {numbers}")
    print(f"Total numbers: {len(numbers)}")
    return numbers

# ---------- MAIN AUTOMATION ----------
def create_whatsapp_group(numbers, group_name):
    # Setup Chrome
    options = webdriver.ChromeOptions()
    options.add_argument("--user-data-dir=./chrome_profile")  # Keep session logged in
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--remote-debugging-port=9222')
    
    try:
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    except Exception as e:
        print(f"Failed to start Chrome: {e}")
        print("Trying with different options...")
        options.add_argument('--headless=new')
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        # Open WhatsApp Web
        print("Opening WhatsApp Web...")
        driver.get("https://web.whatsapp.com/")
        print("Please scan QR code if not already logged in...")
        # WebDriverWait(driver, WAIT_TIME).until(
        #     EC.presence_of_element_located((By.XPATH, "//canvas[@aria-label='Scan me!']")) or
        #     EC.presence_of_element_located((By.XPATH, "//button[@title='New chat']"))
        # )
        print("WhatsApp Web is ready!")

        # Click New Chat -> New Group
        new_chat_btn = WebDriverWait(driver, WAIT_TIME).until(
            EC.presence_of_element_located((By.XPATH, "//button[@title='New chat']"))
        )
        print("Clicking on New Chat button...")
        new_chat_btn.click()
        new_group_btn = WebDriverWait(driver, WAIT_TIME).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(text(),'New group')]"))
        )
        new_group_btn.click()

        # Add each number
        for num in numbers:
            search_box = WebDriverWait(driver, WAIT_TIME).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))
            )
            print(f"Adding number: {num}")
            search_box.clear()
            search_box.send_keys(num)
            time.sleep(3)

            try:
                # Format the number to match WhatsApp's display (add spaces)
                formatted_num = f"+{num[:2]} {num[2:5]} {num[5:]}"  # Converts 923185419281 to +92 318 5419281
                
                # Find the span containing the exact displayed number
                contact_span = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, f"//span[@title='{formatted_num}']"))
                )
                
                # Click the span directly (or its parent if needed)
                contact_span.click()
                
                print(f"✓ Added: {num}")
            except Exception as e:
                print(f"❌ Could not add: {num} (Not found or error: {str(e)})")

        # Click Next
        next_btn = WebDriverWait(driver, WAIT_TIME).until(
            EC.element_to_be_clickable((By.XPATH, "//span[@data-icon='arrow-forward']"))
        )
        next_btn.click()

        # Enter group name
        group_name_input = WebDriverWait(driver, WAIT_TIME).until(
            EC.presence_of_element_located((
                By.XPATH,
                "//div[@aria-label='Group subject (optional)' and @contenteditable='true']"
            ))
        )
        group_name_input.send_keys(group_name)

        # Create group
        create_btn = driver.find_element(By.XPATH, "//span[@data-icon='checkmark-medium']")
        create_btn.click()

        invite_btn = WebDriverWait(driver, WAIT_TIME).until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//div[contains(text(), 'Invite to group')]]"))
        )
        if invite_btn:
            print("Clicking on Invite to Group button...")
            invite_btn.click()

            send_btn = WebDriverWait(driver, WAIT_TIME).until(
                EC.element_to_be_clickable((By.XPATH, '//div[@role="button" and @aria-label="Next"]'))
            )
            send_btn.click()
            print(f"✅ Group '{group_name}' created successfully!")

        else:
            print(f"✅ Group '{group_name}' created successfully!")

    finally:
        time.sleep(5)
        driver.quit()

# ---------- RUN SCRIPT ----------
if __name__ == "__main__":
    numbers_list = read_numbers_from_excel(EXCEL_FILE)
    group_name = os.path.splitext(EXCEL_FILE)[0]
    create_whatsapp_group(numbers_list, group_name)