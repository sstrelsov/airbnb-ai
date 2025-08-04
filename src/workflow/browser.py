import asyncio
import json
import os
from typing import Any, Dict

from browserbase import Browserbase
from browserbase.types.session_create_params import BrowserSettings
from dotenv import load_dotenv
from playwright.async_api import async_playwright
from pydantic import TypeAdapter

load_dotenv()


CONTEXT_CONFIG_FILE = "airdna_context_config.json"


def load_or_create_context_config() -> Dict[str, str]:
    """Load or create Browserbase context config."""
    # Always get fresh env vars for security
    api_key = os.getenv("BROWSERBASE_API_KEY")
    project_id = os.getenv("BROWSERBASE_PROJECT_ID")
    if not api_key or not project_id:
        raise ValueError("Missing BROWSERBASE_API_KEY or BROWSERBASE_PROJECT_ID")

    # Check if we have a saved context
    if os.path.exists(CONTEXT_CONFIG_FILE):
        with open(CONTEXT_CONFIG_FILE) as f:
            saved_config = json.load(f)
            # Return fresh env vars + saved context
            return {
                "api_key": api_key,
                "project_id": project_id,
                "context_id": saved_config["context_id"],
            }

    # Create new context
    bb = Browserbase(api_key=api_key)
    context = bb.contexts.create(project_id=project_id)

    # Only save the context ID, not sensitive data
    config_to_save = {"context_id": context.id}
    with open(CONTEXT_CONFIG_FILE, "w") as f:
        json.dump(config_to_save, f, indent=2)

    return {"api_key": api_key, "project_id": project_id, "context_id": context.id}


def is_login_redirect(url: str) -> bool:
    """Check if URL indicates login is required."""
    return "auth.airdna.co" in url or "/authorize" in url or "login" in url


async def browse_airdna(
    address: str, bedrooms: int | None = None, bathrooms: float | None = None
) -> Dict[str, Any]:
    """Navigate to AirDNA rentalizer with property details."""
    print(f"🌐 Starting AirDNA session for: {address}")

    config = load_or_create_context_config()
    bb = Browserbase(api_key=config["api_key"])

    try:
        # Create optimized session for better performance and interactivity
        session = bb.sessions.create(
            project_id=config["project_id"],
            browser_settings=TypeAdapter(BrowserSettings).validate_python(
                {
                    "context": {"id": config["context_id"], "persist": True},
                    "keepAlive": True,  # Keep session alive longer
                    "viewport": {"width": 1280, "height": 720},  # Standard viewport
                    "stealth": True,  # Enable stealth mode for better compatibility
                }
            ),
        )

        connect_url = session.connect_url
        # Construct the regular live link
        live_link = f"https://www.browserbase.com/sessions/{session.id}"

        # Attempt to get the fullscreen debugger URL for better interactivity
        try:
            live_view_link = bb.sessions.debug(session.id)
            live_view_link = live_view_link.debugger_fullscreen_url
            print(f"🔍 Live View Link: {live_view_link}")
            # Use fullscreen link as primary
            live_link = live_view_link
        except Exception as e:
            print(f"⚠️ Could not get fullscreen URL, using regular: {e}")
            print(f"🔗 Live link (regular): {live_link}")

            print(f"🎭 Connecting to CDP: {connect_url}")

        # Direct playwright connection
        playwright = await async_playwright().start()
        browser = await playwright.chromium.connect_over_cdp(connect_url)

        try:
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else await context.new_page()

            # Build rentalizer URL with parameters
            import urllib.parse

            params = {"address": address}
            if bedrooms is not None:
                params["bedrooms"] = str(bedrooms)
            if bathrooms is not None:
                params["bathrooms"] = str(bathrooms)

            query_string = urllib.parse.urlencode(params)
            rentalizer_url = f"https://app.airdna.co/data/rentalizer?{query_string}"

            print(f"🚀 Navigating to AirDNA rentalizer: {rentalizer_url}")
            try:
                # Use domcontentloaded for faster loading (as recommended by Browserbase)
                await page.goto(
                    rentalizer_url, wait_until="domcontentloaded", timeout=15000
                )
                print(f"📍 Initial URL after navigation: {page.url}")
            except Exception as e:
                print(f"⚠️ Navigation timeout/error: {e}")
                # Try just going to base AirDNA and let it redirect
                print("🔄 Trying fallback navigation to base AirDNA...")
                await page.goto(
                    "https://app.airdna.co",
                    wait_until="domcontentloaded",
                    timeout=10000,
                )
                print(f"📍 Fallback URL after navigation: {page.url}")

            # Wait for potential JavaScript redirects
            await asyncio.sleep(4)
            print(f"📍 URL after 4 seconds: {page.url}")

            # Check for auth redirect
            current_url = page.url
            print(f"🔍 Checking URL for auth redirect: {current_url}")

            if is_login_redirect(current_url):
                print("🔒 Auth redirect detected!")
                print("🔓 Keeping browser session alive for user authentication...")
                # Don't close browser/playwright - keep session alive for auth
                return {
                    "need_auth": True,
                    "sign_in_here": live_link,
                    "message": f"Login required. Browser session is live - please sign in at: {live_link}",
                    "redirected_to": current_url,
                }

            print("✅ No auth redirect detected, successfully on rentalizer")
            # Only close browser if we don't need auth
            try:
                await browser.close()
                await playwright.stop()
            except Exception as e:
                print(f"⚠️ Cleanup warning: {e}")

            return {
                "success": True,
                "message": "Connected to AirDNA rentalizer",
                "url": current_url,
                "live_link": live_link,
            }

        except Exception as inner_e:
            # Handle inner try block errors
            try:
                await browser.close()
                await playwright.stop()
            except Exception:
                pass
            raise inner_e

    except Exception as e:
        # Clean up browser on error
        try:
            if "browser" in locals():
                await browser.close()
            if "playwright" in locals():
                await playwright.stop()
        except Exception:
            pass
        return {"error": f"Browser failed: {str(e)}"}
