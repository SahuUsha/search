import re
import asyncio
from playwright.async_api import async_playwright

# -------------------------------
# ✅ Query Validation
# -------------------------------
def is_valid_query(query: str) -> bool:
    if not query:
        return False
    if len(query.strip()) < 3:
        return False
    if re.match(r'^[^a-zA-Z0-9]+$', query):
        return False
    return True


# -------------------------------
# 🌐 Search Function (Headless)
# -------------------------------
async def search_google(query: str):
    results_data = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Open Google
        await page.goto("https://www.google.com")

        # Accept cookies (if appears)
        try:
            await page.click("button:has-text('Accept')")
        except:
            pass

        # Enter query
        await page.fill('textarea[name="q"]', query)
        await page.keyboard.press("Enter")

        # Wait for results
        await page.wait_for_selector("h3")

        # Extract results
        results = await page.query_selector_all("div.g")

        for result in results[:10]:  # top 10 results
            try:
                title = await result.query_selector("h3")
                link = await result.query_selector("a")
                snippet = await result.query_selector(".VwiC3b")

                results_data.append({
                    "title": await title.inner_text() if title else "",
                    "link": await link.get_attribute("href") if link else "",
                    "snippet": await snippet.inner_text() if snippet else ""
                })
            except:
                continue

        await browser.close()

    return results_data


# -------------------------------
# 🧾 Main Function
# -------------------------------
async def main():
    query = input("Enter your search query: ")

    # Validate query
    if not is_valid_query(query):
        print("❌ Invalid query. Please enter a meaningful search.")
        return

    print("\n🔍 Searching...\n")

    results = await search_google(query)

    if not results:
        print("No results found.")
        return

    # Display results
    for i, res in enumerate(results, 1):
        print(f"{i}. {res['title']}")
        print(f"   🔗 {res['link']}")
        print(f"   📝 {res['snippet']}\n")


# Run the program
if __name__ == "__main__":
    asyncio.run(main())