import pandas as pd
from playwright.sync_api import sync_playwright

BASE = "https://www.techaviv.com"


def scrape_members():
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # Separate pages (important)
        list_page = browser.new_page()
        profile_page = browser.new_page()

        list_page.goto(BASE + "/members")

        print("🚀 Loading all members...")

        # Load all members
        while True:
            try:
                btn = list_page.locator("text=Load More")
                if btn.is_visible():
                    btn.click()
                    list_page.wait_for_timeout(800)
                else:
                    break
            except:
                break

        print("✅ All members loaded")

        cards = list_page.locator(".person-item").all()
        total = len(cards)

        print(f"📊 Total members found: {total}")
        print("⚡ Scraping profiles...\n")

        for i in range(total):
            try:
                card = cards[i]

                # Extract list data
                name = card.locator(".person-name").inner_text()
                designation = card.locator(".person-title").inner_text()
                location = card.locator("[fs-cmsfilter-field='location']").inner_text()

                link = card.locator("a[href*='/people/']").first.get_attribute("href")
                profile_url = BASE + link

                # Visit profile page
                profile_page.goto(profile_url)
                profile_page.wait_for_timeout(500)

                # ✅ Correct LinkedIn extraction
                linkedin = ""
                linkedin_el = profile_page.locator("a.member-social-link")

                if linkedin_el.count() > 0:
                    linkedin = linkedin_el.first.get_attribute("href")

                # ✅ Store ONLY required fields
                results.append({
                    "Name": name,
                    "Designation": designation,
                    "Location": location,
                    "LinkedIn": linkedin
                })

                print(f"🔄 {i+1}/{total} → {name}")

            except Exception as e:
                print(f"⚠️ Error at {i}: {e}")
                continue

        browser.close()

    return results


if __name__ == "__main__":
    data = scrape_members()

    df = pd.DataFrame(data)
    df.to_excel("techaviv_members_clean.xlsx", index=False)

    print("\n✅ DONE! File saved as: techaviv_members_clean.xlsx")