import requests
from bs4 import BeautifulSoup
import re

# -----------------------------------
# ✅ Query Validation
# -----------------------------------
def is_valid_query(query):
    if not query:
        return False
    if len(query.strip()) < 3:
        return False
    if re.match(r'^[^a-zA-Z0-9 ]+$', query):
        return False
    return True


# -----------------------------------
# 🌐 Search Internet (DuckDuckGo)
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
# 🧠 Extract Relevant Sentences
# -----------------------------------
def extract_relevant_text(url, query):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=5)

        soup = BeautifulSoup(res.text, "html.parser")

        # ✅ Get only paragraph content
        paragraphs = soup.find_all("p")

        text = " ".join([p.get_text() for p in paragraphs]).lower()

        # Clean text
        text = re.sub(r'\s+', ' ', text)

        sentences = re.split(r'(?<=[.!?]) +', text)

        keywords = query.lower().split()

        matched = []

        for sent in sentences:
            if any(word in sent for word in keywords):
                cleaned = sent.strip()

                # filter useless sentences
                if len(cleaned) > 50 and "http" not in cleaned:
                    matched.append(cleaned)

        return matched[:3]

    except:
        return []


# -----------------------------------
# 🎨 Clean Output Formatter
# -----------------------------------
def print_structured_output(query, all_text, sources, total_results):
    unique_lines = list(dict.fromkeys(all_text))

    if unique_lines:
        print(unique_lines[0].split(".")[0].capitalize() + ".")
    else:
        print("No reliable answer found.")

# -----------------------------------
# 🚀 Main Function
# -----------------------------------
def validate_fact(query):
    print(f"\n🔍 Searching for: {query}\n")

    if not is_valid_query(query):
        print("❌ Invalid query. Please enter a meaningful search.")
        return

    results = search_duckduckgo(query)

    if not results:
        print("❌ No search results found")
        return

    print(f"✅ Found {len(results)} results\n")

    all_text = []
    sources = []

    for title, link in results:
        print(f"🔎 Checking: {title}")

        matched = extract_relevant_text(link, query)

        if matched:
            all_text.extend(matched)
            sources.append(link)

    if not all_text:
        print("⚠️ Could not extract meaningful info")
        return

    # ✅ Final Output
    print_structured_output(query, all_text, sources, len(results))


# -----------------------------------
# ▶️ RUN PROGRAM
# -----------------------------------git
if __name__ == "__main__":
    user_query = input("Enter your search query: ")
    validate_fact(user_query)