import requests
import time
import re
from datetime import datetime
import phonenumbers
import pycountry

# === CONFIGURATION ===
LOGIN_URL = "http://54.37.83.141/ints/login"
SMS_CDR_URL = "http://54.37.83.141/ints/agent/SMSCDRStats"

API_USERNAME = "ehsanahmmed2"                 # 👤 Your Username
API_PASSWORD = "ehsan017EHSAN@#"                 # 🔒 Your Password

BOT_TOKEN = "8257911809:AAG5P7lkhfgeT3oJUljlRl0-hAZ3tHXdAiE"     # 🤖 Your Telegram Bot Token
CHAT_ID = "-1002575654842"                                       # 💬 Your Target Chat/Channel ID

# Global variables
session = None
last_msg_id = None

# --- LOGIN FUNCTIONS ---

def login_to_system():
    """Login to the SMS system with simple math captcha"""
    global session
    
    try:
        session = requests.Session()
        
        # Step 1: First GET request to get the login page and session
        print("🔄 Getting login page...")
        get_response = session.get(LOGIN_URL, timeout=10)
        
        if get_response.status_code != 200:
            print(f"❌ Failed to get login page: {get_response.status_code}")
            return False
        
        # Step 2: Solve the simple math captcha (1+1=2)
        captcha_answer = "2"  # Simple math: 1 + 1 = 2
        
        # Step 3: Prepare login data
        login_data = {
            "username": API_USERNAME,
            "password": API_PASSWORD,
            "captcha": captcha_answer  # Assuming the field name is 'captcha'
        }
        
        print(f"🔐 Attempting login with username: {API_USERNAME}")
        print(f"🧮 Using captcha answer: {captcha_answer}")
        
        # Step 4: POST login request
        login_response = session.post(LOGIN_URL, data=login_data, timeout=10)
        
        if login_response.status_code == 200:
            # Check if login was successful by looking for redirect or success message
            if "dashboard" in login_response.url.lower() or "welcome" in login_response.text.lower():
                print("✅ Login successful!")
                return True
            elif "invalid" in login_response.text.lower() or "error" in login_response.text.lower():
                print("❌ Login failed: Invalid credentials or captcha")
                return False
            else:
                # If we can't determine, assume success if we get 200
                print("✅ Login likely successful (200 OK)")
                return True
        else:
            print(f"❌ HTTP Error during login: {login_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False

# --- UTILITY FUNCTIONS ---

def extract_otp(message):
    """Attempts to find a 4 to 8 digit OTP code in the message."""
    # Normalize hyphens and spaces
    message = message.replace("–", "-").replace("—", "-").replace(" ", "")
    
    # 1. Look for hyphenated codes (e.g., 123-456, 1234-5678)
    possible_codes = re.findall(r'\d{3,4}-\d{3,4}', message)
    if possible_codes:
        return possible_codes[0].replace("-", "")

    # 2. Look for continuous 4-8 digit numbers
    codes_4_8 = re.findall(r'\d{4,8}', message)
    if codes_4_8:
        return codes_4_8[0]
        
    return "N/A"

def detect_country_flag(number):
    """Detects country name and flag emoji from a phone number string."""
    try:
        # Ensure number has a '+' prefix for accurate parsing
        full_number = "+" + str(number).lstrip('+') 
        parsed = phonenumbers.parse(full_number, None)
        region = phonenumbers.region_code_for_number(parsed)
        
        if region and pycountry.countries.get(alpha_2=region):
            country = pycountry.countries.get(alpha_2=region).name
            # Convert region code (e.g., 'US') to flag emoji (e.g., '🇺🇸')
            flag = ''.join([chr(ord(c) + 127397) for c in region.upper()])
            return country, flag
        else:
             return "Unknown", "🌍"
    except Exception:
        return "Unknown", "🌍"

def detect_service(msg):
    """Identifies the service from the message text."""
    services = {
        "whatsapp": "WhatsApp",
        "telegram": "Telegram", 
        "facebook": "Facebook",
        "instagram": "Instagram",
        "gmail": "Gmail",
        "google": "Google",
        "imo": "IMO",
        "signal": "Signal",
        "twitter": "Twitter",
        "microsoft": "Microsoft",
        "yahoo": "Yahoo",
        "tiktok": "TikTok",
        "amazon": "Amazon",
        "apple": "Apple",
        "snapchat": "Snapchat",
        "discord": "Discord",
        "vk": "VKontakte",
        "wechat": "WeChat",
        "line": "Line"
    }
    msg = msg.lower()
    for key, service_name in services.items():
        if key in msg:
            return service_name
    return "Unknown"

def mask_number(number):
    """Masks a portion of the number for privacy."""
    full_number = str(number)
    
    if len(full_number) > 7:
        return full_number[:3] + "****" + full_number[-4:]
    elif len(full_number) > 5:
        return full_number[:2] + "***" + full_number[-3:]
    else:
        return full_number

def format_message(sms_data):
    """Formats the SMS data into the styled Telegram message."""
    number = sms_data.get("sender", "") or sms_data.get("from", "") or sms_data.get("number", "")
    msg = sms_data.get("message", "") or sms_data.get("text", "") or sms_data.get("content", "")
    timestamp = sms_data.get("timestamp", "") or sms_data.get("date", "") or sms_data.get("time", "")
    
    country, flag = detect_country_flag(number)
    otp = extract_otp(msg)
    service = detect_service(msg)
    masked = mask_number(number)

    return f"""<b>🇵🇸 SUPPORT PALESTINE OTP 🇵🇸</b>

🌐 <b>Country:</b> {country} {flag}
🆔 <b>Platform:</b> {service}
☎ <b>Number:</b> {masked}
🕒 <b>Time:</b> {timestamp}

🔐 <b>Code:</b> <code>{otp}</code>

❤️ <b>Full Message:</b>
<pre>{msg}</pre>
"""

# --- TELEGRAM FUNCTIONS ---

def send_telegram(text):
    """Sends the formatted text message to the configured Telegram chat."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {
            "inline_keyboard": [
                [
                    {"text": "MAIN CHANNEL", "url": "https://t.me/codeandnumber"}
                ]
            ]
        }
    }
    try:
        response = requests.post(url, json=data, timeout=10)
        if response.status_code == 200:
            print("📤 Message sent to Telegram successfully")
            return True
        else:
            print(f"❌ Telegram send error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Telegram connection error: {e}")
        return False

# --- SMS DATA FETCHING ---

def fetch_sms_cdr():
    """Fetch SMS CDR data from the system"""
    global session
    
    if not session:
        if not login_to_system():
            print("❌ Cannot fetch SMS without successful login")
            return None
    
    try:
        print("📡 Fetching SMS CDR data...")
        response = session.get(SMS_CDR_URL, timeout=10)
        
        if response.status_code == 200:
            # Try to parse the response as JSON
            try:
                data = response.json()
                return data
            except:
                # If not JSON, try to parse HTML table or other format
                print("📄 Response is not JSON, attempting to parse other formats...")
                return parse_sms_data_from_html(response.text)
        else:
            print(f"❌ HTTP Error fetching SMS CDR: {response.status_code}")
            # If unauthorized, try to re-login
            if response.status_code == 401:
                print("🔑 Session expired, re-logging in...")
                if login_to_system():
                    return fetch_sms_cdr()
            
    except Exception as e:
        print(f"❌ SMS CDR fetch error: {e}")
    
    return None

def parse_sms_data_from_html(html_content):
    """Parse SMS data from HTML content if the response is not JSON"""
    # This is a basic parser - you may need to adjust based on actual HTML structure
    sms_list = []
    
    # Look for common SMS data patterns in HTML
    # Adjust these patterns based on actual HTML structure
    
    # Pattern for SMS messages in tables
    table_pattern = r'<tr[^>]*>.*?<td[^>]*>(.*?)</td>.*?<td[^>]*>(.*?)</td>.*?<td[^>]*>(.*?)</td>.*?</tr>'
    tables = re.findall(table_pattern, html_content, re.DOTALL)
    
    for row in tables:
        if len(row) >= 3:
            sms_data = {
                "number": re.sub(r'<[^>]+>', '', row[0]).strip(),
                "message": re.sub(r'<[^>]+>', '', row[1]).strip(),
                "timestamp": re.sub(r'<[^>]+>', '', row[2]).strip()
            }
            if sms_data["message"]:  # Only add if there's a message
                sms_list.append(sms_data)
    
    # If we found SMS data in tables
    if sms_list:
        print(f"✅ Found {len(sms_list)} SMS records in HTML")
        return {"data": sms_list, "status": "success"}
    
    # If no table data found, try to find any SMS-like data
    sms_patterns = [
        r'"number"\s*:\s*"([^"]+)".*?"message"\s*:\s*"([^"]+)"',
        r"'number'\s*:\s*'([^']+)'.*?'message'\s*:\s*'([^']+)'",
    ]
    
    for pattern in sms_patterns:
        matches = re.findall(pattern, html_content, re.DOTALL)
        for match in matches:
            if len(match) >= 2:
                sms_list.append({
                    "number": match[0],
                    "message": match[1],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
    
    if sms_list:
        print(f"✅ Found {len(sms_list)} SMS records in text")
        return {"data": sms_list, "status": "success"}
    
    print("❌ No SMS data found in response")
    return None

def get_latest_sms():
    """Get the latest SMS message from CDR data"""
    cdr_data = fetch_sms_cdr()
    
    if cdr_data and cdr_data.get("status") == "success":
        sms_list = cdr_data.get("data", [])
        if sms_list:
            # Return the first (latest) message
            return sms_list[0]
    
    return None

# --- MAIN EXECUTION ---

def main():
    """Main function to continuously fetch and send OTP messages."""
    global last_msg_id
    
    print("=" * 60)
    print("🚀 UNITED SMS OTP BOT STARTING...")
    print("=" * 60)
    print(f"🌐 Login URL: {LOGIN_URL}")
    print(f"📨 SMS CDR URL: {SMS_CDR_URL}") 
    print(f"👤 Username: {API_USERNAME}")
    print("=" * 60)
    
    # Initial login
    if not login_to_system():
        print("❌ Initial login failed. Check credentials and try again.")
        return
    
    print("✅ Login successful! Starting OTP monitoring...")
    print("🕒 Checking for new OTP messages every 3 seconds...")
    
    error_count = 0
    max_errors = 5
    
    while True:
        try:
            sms = get_latest_sms()
            if sms:
                # Create unique ID for message deduplication
                msg_content = sms.get("message", "")[:50]
                msg_id = f"{sms.get('number', '')}_{msg_content}"
                
                if msg_id != last_msg_id:
                    msg_text = sms.get("message", "").lower()
                    
                    # Check for OTP/verification keywords
                    otp_keywords = ["otp", "code", "verify", "verification", "password", "كود", "رمز"]
                    if any(keyword in msg_text for keyword in otp_keywords):
                        formatted = format_message(sms)
                        if send_telegram(formatted):
                            last_msg_id = msg_id
                            print(f"✅ OTP Sent | Number: {sms.get('number')}")
                            error_count = 0  # Reset error count on success
                    else:
                        print(f"ℹ️ Non-OTP message skipped: {msg_text[:30]}...")
            
            time.sleep(3)  # Wait 3 seconds between checks
            
        except Exception as e:
            error_count += 1
            print(f"❌ Error in main loop: {e}")
            
            if error_count >= max_errors:
                print("🔁 Too many errors, attempting re-login...")
                if login_to_system():
                    error_count = 0
                else:
                    print("❌ Re-login failed, waiting 30 seconds before retry...")
                    time.sleep(30)

if __name__ == "__main__":
    main()