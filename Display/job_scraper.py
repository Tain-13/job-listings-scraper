import requests
from bs4 import BeautifulSoup
import csv
import json
import os
from datetime import datetime


#  CONFIG
BASE_URL = "https://realpython.github.io/fake-jobs/" 
OUTPUT_FOLDER = "output"


#  STEP 1: Fetch the webpage
def fetch_page(url):
    print(f"\n🌐 Fetching data from: {url}")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        print("✅ Page fetched successfully!")
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching page: {e}")
        return None


#  STEP 2: Parse & Scrape job data
def scrape_jobs(html):
    print("\n🔍 Scraping job listings...")
    soup = BeautifulSoup(html, "html.parser")

    jobs = []
    job_cards = soup.find_all("div", class_="card-content")

    for card in job_cards:
        title    = card.find("h2", class_="title is-5").text.strip()
        company  = card.find("h3", class_="subtitle is-6 company").text.strip()
        location = card.find("p", class_="location").text.strip()

        # Get apply link
        apply_link = card.find("a", string="Apply")
        link = apply_link["href"] if apply_link else "N/A"

        jobs.append({
            "title"   : title,
            "company" : company,
            "location": location,
            "apply"   : link,
            "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    print(f"✅ Found {len(jobs)} job listings!")
    return jobs


#  STEP 3: Save to CSV
def save_to_csv(jobs, filename):
    filepath = os.path.join(OUTPUT_FOLDER, filename)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
        writer.writeheader()
        writer.writerows(jobs)
    print(f"📄 CSV saved  → {filepath}")



#  STEP 4: Save to JSON
def save_to_json(jobs, filename):
    filepath = os.path.join(OUTPUT_FOLDER, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=4, ensure_ascii=False)
    print(f"📋 JSON saved → {filepath}")


#  STEP 5: Display results in terminal
def display_jobs(jobs, limit=5):
    print(f"\n{'='*50}")
    print(f"  📋 Top {limit} Job Listings")
    print(f"{'='*50}")
    for i, job in enumerate(jobs[:limit], 1):
        print(f"\n  [{i}] {job['title']}")
        print(f"      🏢 Company  : {job['company']}")
        print(f"      📍 Location : {job['location']}")
        print(f"      🔗 Apply    : {job['apply']}")
    print(f"\n{'='*50}")



#  STEP 6: Filter jobs by keyword
def filter_jobs(jobs, keyword):
    keyword = keyword.lower()
    filtered = [
        job for job in jobs
        if keyword in job["title"].lower() or keyword in job["company"].lower()
    ]
    print(f"\n🔎 Filter '{keyword}' → {len(filtered)} results found.")
    return filtered



#  MAIN
def main():
    print("=" * 50)
    print("   🕷️  Job Listings Web Scraper — by Tain")
    print("=" * 50)

    # Create output folder
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # Fetch page
    html = fetch_page(BASE_URL)
    if not html:
        return

    # Scrape jobs
    jobs = scrape_jobs(html)
    if not jobs:
        print("❌ No jobs found.")
        return

    # Display top 5
    display_jobs(jobs, limit=5)

    # Ask user to filter
    print("\n🔎 Want to filter jobs by keyword?")
    keyword = input("   Enter keyword (or press Enter to skip): ").strip()
    if keyword:
        jobs = filter_jobs(jobs, keyword)
        if not jobs:
            print("No matching jobs found.")
            return
        display_jobs(jobs, limit=5)

    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_to_csv(jobs, f"jobs_{timestamp}.csv")
    save_to_json(jobs, f"jobs_{timestamp}.json")

    print(f"\n✅ Done! {len(jobs)} jobs saved to '{OUTPUT_FOLDER}/' folder.")
    


if __name__ == "__main__":
    main()

