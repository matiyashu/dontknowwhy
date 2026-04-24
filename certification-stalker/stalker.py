"""
certification-stalker
Counts public LinkedIn profiles at a given company that mention specific
AI/ML certifications, using the Google Custom Search API.

Why Google CSE instead of scraping LinkedIn directly:
- LinkedIn scraping violates their ToS and gets accounts banned.
- Google CSE reads Google's public index, which is ToS-safer.

Cost:
- Google Custom Search free tier = 100 queries/day.
- This script is hard-capped at 95 queries to stay inside the free tier.
- To guarantee $0: keep billing DISABLED on the Google Cloud project.
  Without billing, the API returns an error once the quota is hit; it
  cannot charge you.
"""

import time
import requests
import pandas as pd

API_KEY = "YOUR_GOOGLE_API_KEY"      # console.cloud.google.com
CX      = "YOUR_SEARCH_ENGINE_ID"    # programmablesearchengine.google.com
COMPANY = "Mastercard"

DAILY_FREE_LIMIT = 100
SAFETY_BUFFER    = 5
MAX_QUERIES      = DAILY_FREE_LIMIT - SAFETY_BUFFER

CERTS = [
    "AWS Certified Machine Learning",
    "AWS Certified AI Practitioner",
    "Google Cloud Professional Machine Learning Engineer",
    "Microsoft Certified Azure AI Engineer",
    "TensorFlow Developer Certificate",
    "DeepLearning.AI",
    "IBM AI Engineering",
    "Databricks Machine Learning",
    "Anthropic",
]


def google_search(query, start):
    url = "https://www.googleapis.com/customsearch/v1"
    params = {"key": API_KEY, "cx": CX, "q": query, "num": 10, "start": start}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def main():
    pages_per_cert = max(1, MAX_QUERIES // len(CERTS))
    print(f"Budget: {MAX_QUERIES} queries total, {pages_per_cert} pages per cert")

    query_count = 0
    results = {}

    for cert in CERTS:
        if query_count >= MAX_QUERIES:
            print("Hit free-tier cap, stopping.")
            break
        profiles = set()
        for page in range(pages_per_cert):
            if query_count >= MAX_QUERIES:
                break
            start = 1 + page * 10
            try:
                data = google_search(
                    f'site:linkedin.com/in "{COMPANY}" "{cert}"', start
                )
                query_count += 1
            except requests.HTTPError as e:
                print(f"  {cert}: stopped ({e.response.status_code})")
                break
            items = data.get("items", [])
            if not items:
                break
            for it in items:
                link = it.get("link", "").split("?")[0]
                if "/in/" in link:
                    profiles.add(link)
            time.sleep(1)
        results[cert] = profiles
        print(f"{cert}: {len(profiles)} profiles  (queries used: {query_count})")

    all_profiles = set().union(*results.values()) if results else set()
    print(f"\nTotal queries used: {query_count}/{DAILY_FREE_LIMIT}")
    print(f"Unique profiles: {len(all_profiles)}")

    df = pd.DataFrame(
        [(c, len(p)) for c, p in results.items()],
        columns=["Certification", "Profile count"],
    ).sort_values("Profile count", ascending=False)
    print(df.to_string(index=False))

    out = f"{COMPANY.lower()}_ai_certified.csv"
    pd.DataFrame({"profile_url": sorted(all_profiles)}).to_csv(out, index=False)
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
