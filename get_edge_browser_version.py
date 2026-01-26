import os
import sys
import time
import re
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.edge.options import Options

def get_edge_version():
    """
    Launches Edge browser using Selenium and extracts the version from edge://settings/help
    """
    print("Setting up Edge driver...")
    
    # Configure Edge options
    edge_options = Options()
    # Run in headless mode so it doesn't pop up a visible window
    edge_options.add_argument("--headless=new") 
    edge_options.add_argument("--disable-gpu")
    
    # Suppress logging of DevTools and USB errors
    edge_options.add_argument("--log-level=3")
    edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    driver = None
    
    try:
        # 1. Try to find local msedgedriver.exe first (manual fallback)
        local_driver_path = os.path.join(os.getcwd(), 'msedgedriver.exe')
        service = None
        
        if os.path.exists(local_driver_path):
            print(f"Found local driver at: {local_driver_path}")
            service = Service(executable_path=local_driver_path)
            # Verify version compatibility might fail here if mismatched, but better than nothing
        else:
            # 2. Try automated install via webdriver_manager
            try:
                print("Attempting to download driver via webdriver_manager...")
                service = Service(EdgeChromiumDriverManager().install())
            except Exception as e:
                print(f"Warning: Automated driver download failed ({e}).")
                print("Checking if msedgedriver is in PATH...")
                # 3. Fallback to PATH (let Selenium find it)
                service = Service() # default looks in PATH
        
        try:
            driver = webdriver.Edge(service=service, options=edge_options)
        except Exception as e:
            if "executable needs to be in PATH" in str(e) or "Message: 'msedgedriver' executable needs to be in PATH" in str(e):
                 return """
Error: Edge Driver not found.

The script could not download the driver automatically (likely network issue) 
and 'msedgedriver.exe' was not found locally or in PATH.

FIX:
1. Open Edge and check version at edge://settings/help
2. Go to: https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/
3. Download the driver matching your version.
4. Extract 'msedgedriver.exe' into this folder:
   """ + os.getcwd() + """
5. Run this script again.
"""
            raise e

        print("Detecting version via Chrome DevTools Protocol (CDP)...")
        try:
            # 1. Best Method: Get version directly from the browser process via CDP
            # This returns accurate version like "120.0.2210.91"
            version_info = driver.execute_cdp_cmd("Browser.getVersion", {})
            product_version = version_info.get("product", "").replace("Edg/", "").replace("Chrome/", "")
            if product_version:
                return product_version
        except Exception as e:
            print(f"CDP method failed: {e}")

        print("Falling back to navigator.userAgentData...")
        try:
            # 2. Modern Method: User-Agent Client Hints (Async JS)
            # We need to wait for the async calls, so we wrap it in a Promise for execute_script
            result = driver.execute_script("""
                return navigator.userAgentData.getHighEntropyValues(['uaFullVersion'])
                    .then(ua => ua.uaFullVersion);
            """)
            if result:
                 return result
        except Exception as e:
            print(f"Client Hints method failed: {e}")

        # 3. Fallback: Capabilities (Driver's view of the browser)
        if 'browserVersion' in driver.capabilities:
             return driver.capabilities['browserVersion']

        # 4. Last Resort: User-Agent string (often reduced to 0.0.0)
        user_agent = driver.execute_script("return navigator.userAgent;")
        match = re.search(r"Edg/(\d+\.\d+\.\d+\.\d+)", user_agent)
        if match:
            return match.group(1)

        return f"Version not found. UA: {user_agent}"
            
    except Exception as e:
        import traceback
        return f"Error: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
    finally:
        # Make sure to close the browser
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    version = get_edge_version()
    print(f"\nDetected Edge Version: {version}")
