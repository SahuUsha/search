import requests
from bs4 import BeautifulSoup
import re

# -----------------------------------
# Search Internet
# -----------------------------------
def search_duckduckgo(query):
    url = "https://html.duckduckgo.com/html/"
    data = {"q": query}
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.post(url, data=data, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    results = []
    for a in soup.find_all("a", class_="result__a", limit=5):
        results.append((a.text, a.get("href")))

    return results


# -----------------------------------
# Extract useful sentences
# -----------------------------------
def extract_relevant_text(url, query):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(res.text, "html.parser")

        for tag in soup(["script", "style"]):
            tag.decompose()

        text = soup.get_text().lower()

        sentences = text.split(".")
        keywords = query.lower().split()

        matched = []

        for sent in sentences:
            if any(word in sent for word in keywords):
                matched.append(sent.strip())

        return matched[:3]

    except:
        return []


def print_structured_output(query, all_text, sources, total_results):
    print("\n" + "="*60)

    print("🔍 QUERY")
    print("-"*60)
    print(query)

    print("\n📌 ANSWER")
    print("-"*60)

    # remove duplicates properly
    unique_lines = list(dict.fromkeys(all_text))

    if unique_lines:
        for i, line in enumerate(unique_lines[:5], 1):
            print(f"✔ {line}")
    else:
        print("No clean information found")

    print("\n🔗 SOURCES")
    print("-"*60)
    for i, s in enumerate(sources[:3], 1):
        print(f"[{i}] {s}")

    print("\n📊 SUMMARY")
    print("-"*60)
    print(f"Total Sources Checked : {total_results}")
    print(f"Clean Facts Extracted : {len(unique_lines[:5])}")

    print("="*60 + "\n")
# -----------------------------------
# Main Function
# -----------------------------------
def validate_fact(query):
    print(f"\n🔍 Searching for: {query}\n")

    results = search_duckduckgo(query)

    if not results:
        print("❌ No search results found")
        return

    print(f"Found {len(results)} results\n")

    all_text = []
    sources = []

    for title, link in results:
        print(f"Checking: {title}")

        matched = extract_relevant_text(link, query)

        if matched:
            all_text.extend(matched)
            sources.append(link)

    if not all_text:
        print("⚠️ Could not extract meaningful info")
        return

    # ✅ NEW structured output
    print_structured_output(query, all_text, sources, len(results))


# -------------------------
# TEST
# -------------------------
validate_fact("new states of india and give state name changes")