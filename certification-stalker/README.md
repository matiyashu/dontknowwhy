# certification-stalker

Counts public LinkedIn profiles at a given company that mention specific AI/ML certifications, using the **Google Custom Search API**.

## Why not scrape LinkedIn directly?

- LinkedIn's ToS forbids automated scraping; accounts get banned.
- Google CSE reads Google's public index, which is ToS-safer.
- Tradeoff: Google indexes only a fraction of LinkedIn profiles, so the counts here are a **lower bound**, not the true total.

## Cost

- Google Custom Search free tier = **100 queries/day**.
- The script is hard-capped at **95 queries** to stay inside the free tier.
- **To guarantee $0:** keep billing **disabled** on the Google Cloud project that owns the API key. Without billing, the API returns an HTTP 429 once quota is hit — it cannot charge you.

## Setup

1. **API key** — https://console.cloud.google.com/apis/credentials → enable *Custom Search API* → create key.
2. **Search engine ID (`cx`)** — https://programmablesearchengine.google.com/ → create engine → set to "Search the entire web" → copy the Search engine ID.
3. Paste both into the `API_KEY` and `CX` constants at the top of `stalker.py` (or the first code cell of `stalker_colab.ipynb`).

## Run

**Colab:** upload `stalker_colab.ipynb` to https://colab.research.google.com/ and run all cells.

**Local:**
```bash
pip install requests pandas
python stalker.py
```

## Output

- Console: per-certification profile counts + total unique profiles.
- File: `<company>_ai_certified.csv` with one profile URL per row.

## Customizing

- Change `COMPANY` to any employer name.
- Edit the `CERTS` list to add/remove certifications.
- Each certification consumes up to 10 queries (1 page = 10 results). With 9 certs and a 95-query budget, the script runs ~10 pages total distributed across certs.

## Caveats

- Results match *any* profile mentioning the certification text — verify a sample manually.
- No real "Claude certification" exists as of April 2026; `"Anthropic"` is included as a catch-all for anyone listing Anthropic-related credentials.
