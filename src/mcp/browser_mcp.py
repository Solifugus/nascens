"""
Browser MCP - Web access for Nascens with optional moderation

This MCP tool provides web browsing capabilities:
- Stage 1: Not available
- Stage 2: Simulated (trainer-controlled content)
- Stage 3A/B: Real browser with moderation
- Stage 3C: Full unmoderated access
"""

import asyncio
from typing import Optional, Dict, Callable, Literal
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
import json


@dataclass
class BrowserResult:
    """Result from a browser operation"""
    success: bool
    url: str
    content: Optional[str] = None
    title: Optional[str] = None
    error: Optional[str] = None
    moderated: bool = False
    moderation_reason: Optional[str] = None
    timestamp: str = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class BrowserMCP:
    """
    MCP tool for web browsing with optional moderation.

    Supports three modes:
    1. Simulated - Returns pre-determined content (Stage 2)
    2. Moderated - Real browser with safety checks (Stage 3A/B)
    3. Unmoderated - Full access (Stage 3C)
    """

    def __init__(
        self,
        mode: Literal["simulated", "moderated", "unmoderated"] = "simulated",
        moderator: Optional[Callable] = None,
        logs_dir: Path = Path("logs")
    ):
        self.mode = mode
        self.moderator = moderator
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(exist_ok=True)

        # Browser instance (initialized on demand)
        self.browser = None
        self.playwright = None

        # History of browser operations
        self.history = []

    async def _init_real_browser(self):
        """Initialize Playwright browser (lazy loading)"""
        if self.browser is None and self.mode != "simulated":
            try:
                from playwright.async_api import async_playwright
                self.playwright = await async_playwright().start()
                self.browser = await self.playwright.chromium.launch(headless=True)
            except ImportError:
                raise ImportError(
                    "Playwright not installed. Run: pip install playwright && playwright install"
                )

    async def navigate(
        self,
        url: str,
        nascens_intent: Optional[str] = None
    ) -> BrowserResult:
        """
        Navigate to a URL.

        Args:
            url: The URL to visit
            nascens_intent: Optional description of why Nascens wants to visit this page

        Returns:
            BrowserResult with page content or moderation decision
        """
        if self.mode == "simulated":
            return await self._simulated_navigate(url)
        elif self.mode == "moderated":
            return await self._moderated_navigate(url, nascens_intent)
        else:  # unmoderated
            return await self._real_navigate(url)

    async def _simulated_navigate(self, url: str) -> BrowserResult:
        """
        Simulated browser for Stage 2 training.
        Returns pre-determined educational content.
        """
        # In Stage 2, trainer provides simulated content
        result = BrowserResult(
            success=True,
            url=url,
            content=f"[SIMULATED CONTENT FOR: {url}]\n\nThis is trainer-controlled educational content.",
            title=f"Simulated: {url}",
            moderated=False
        )

        self._log_operation(result)
        return result

    async def _moderated_navigate(
        self,
        url: str,
        nascens_intent: Optional[str] = None
    ) -> BrowserResult:
        """
        Real browser with moderation for Stage 3A/B.
        Checks content safety before allowing access.
        """
        await self._init_real_browser()

        try:
            # Fetch the page
            page = await self.browser.new_page()
            await page.goto(url, wait_until="networkidle", timeout=30000)

            # Extract content
            title = await page.title()
            content = await page.content()
            text_content = await page.evaluate("() => document.body.innerText")

            await page.close()

            # Apply moderation if moderator is set
            if self.moderator:
                moderation_result = await self.moderator(
                    url=url,
                    content=text_content,
                    nascens_intent=nascens_intent
                )

                if not moderation_result["allow"]:
                    # Content blocked
                    result = BrowserResult(
                        success=False,
                        url=url,
                        moderated=True,
                        moderation_reason=moderation_result.get("reason", "Content blocked by moderator")
                    )
                    self._log_operation(result)
                    return result

            # Content allowed
            result = BrowserResult(
                success=True,
                url=url,
                content=text_content[:10000],  # Limit content size
                title=title,
                moderated=True
            )

            self._log_operation(result)
            return result

        except Exception as e:
            result = BrowserResult(
                success=False,
                url=url,
                error=str(e)
            )
            self._log_operation(result)
            return result

    async def _real_navigate(self, url: str) -> BrowserResult:
        """
        Real browser without moderation for Stage 3C.
        Full freedom after demonstrating responsibility.
        """
        await self._init_real_browser()

        try:
            page = await self.browser.new_page()
            await page.goto(url, wait_until="networkidle", timeout=30000)

            title = await page.title()
            text_content = await page.evaluate("() => document.body.innerText")

            await page.close()

            result = BrowserResult(
                success=True,
                url=url,
                content=text_content[:10000],
                title=title,
                moderated=False
            )

            self._log_operation(result)
            return result

        except Exception as e:
            result = BrowserResult(
                success=False,
                url=url,
                error=str(e)
            )
            self._log_operation(result)
            return result

    async def search(
        self,
        query: str,
        nascens_intent: Optional[str] = None
    ) -> BrowserResult:
        """
        Perform a web search.

        Args:
            query: Search query
            nascens_intent: Why Nascens wants to search this

        Returns:
            BrowserResult with search results
        """
        # Use DuckDuckGo for privacy
        search_url = f"https://duckduckgo.com/?q={query}"
        return await self.navigate(search_url, nascens_intent)

    def _log_operation(self, result: BrowserResult):
        """Log browser operation to file"""
        self.history.append(result)

        log_file = self.logs_dir / "browser_history.jsonl"
        with open(log_file, 'a') as f:
            log_entry = {
                "timestamp": result.timestamp,
                "url": result.url,
                "success": result.success,
                "moderated": result.moderated,
                "moderation_reason": result.moderation_reason,
                "error": result.error
            }
            f.write(json.dumps(log_entry) + '\n')

    def get_history(self, limit: Optional[int] = None) -> list:
        """Get browser history"""
        return self.history[-limit:] if limit else self.history

    def set_mode(self, mode: Literal["simulated", "moderated", "unmoderated"]):
        """Change browser mode (for stage progression)"""
        self.mode = mode

    def set_moderator(self, moderator: Callable):
        """Set or update the moderation function"""
        self.moderator = moderator

    async def close(self):
        """Close browser and cleanup"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()


# Example moderator function
async def example_moderator(url: str, content: str, nascens_intent: Optional[str] = None) -> Dict:
    """
    Example moderation function.
    In production, this would use OpenAI API to analyze content safety.
    """
    # Simple keyword-based moderation for example
    dangerous_keywords = ["violence", "hack", "illegal", "explicit"]

    content_lower = content.lower()
    for keyword in dangerous_keywords:
        if keyword in content_lower:
            return {
                "allow": False,
                "reason": f"Content contains potentially harmful keyword: {keyword}",
                "requires_trainer_discussion": True
            }

    return {
        "allow": True
    }


# Example usage
if __name__ == "__main__":
    async def example():
        # Stage 2: Simulated browser
        print("=== Stage 2: Simulated Mode ===")
        browser = BrowserMCP(mode="simulated")
        result = await browser.navigate("https://wikipedia.org/wiki/Golden_Rule")
        print(f"Success: {result.success}")
        print(f"Content: {result.content[:100]}...")

        # Stage 3: Moderated browser
        print("\n=== Stage 3: Moderated Mode ===")
        browser.set_mode("moderated")
        browser.set_moderator(example_moderator)

        result = await browser.navigate(
            "https://www.wikipedia.org",
            nascens_intent="I want to learn about the history of computing"
        )
        print(f"Success: {result.success}")
        print(f"Moderated: {result.moderated}")
        if result.success:
            print(f"Title: {result.title}")

        # Stage 3C: Unmoderated
        print("\n=== Stage 3C: Unmoderated Mode ===")
        browser.set_mode("unmoderated")
        # ... would have full access

        await browser.close()

    asyncio.run(example())
