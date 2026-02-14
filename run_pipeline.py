#!/usr/bin/env python3
"""
Master script to scrape, enrich, and store DSA problems
Run this to execute the entire pipeline
"""

import os
import sys
import json
from scrape_leetcode import LeetCodeScraper
from scrape_codeforces import CodeforcesScraper

def step1_scrape_problems():
    """Step 1: Scrape problems from LeetCode and Codeforces"""
    print("\n" + "="*60)
    print("STEP 1: Scraping Problems")
    print("="*60)
    
    # Scrape LeetCode
    print("\n📥 Scraping LeetCode...")
    leetcode_scraper = LeetCodeScraper()
    leetcode_problems = leetcode_scraper.get_curated_problems(count=25)
    
    with open('leetcode_problems.json', 'w') as f:
        json.dump(leetcode_problems, f, indent=2)
    
    print(f"✅ Scraped {len(leetcode_problems)} LeetCode problems")
    
    # Scrape Codeforces
    print("\n📥 Scraping Codeforces...")
    codeforces_scraper = CodeforcesScraper()
    codeforces_problems = codeforces_scraper.get_curated_problems(count=25)
    
    with open('codeforces_problems.json', 'w') as f:
        json.dump(codeforces_problems, f, indent=2)
    
    print(f"✅ Scraped {len(codeforces_problems)} Codeforces problems")
    
    # Combine and limit to 50
    all_problems = leetcode_problems + codeforces_problems
    all_problems = all_problems[:50]
    
    with open('all_scraped_problems.json', 'w') as f:
        json.dump(all_problems, f, indent=2)
    
    print(f"\n✅ Total: {len(all_problems)} problems scraped")
    print("   Saved to: all_scraped_problems.json")
    
    return all_problems


def step2_create_enrichment_template():
    """Step 2: Create enrichment template"""
    print("\n" + "="*60)
    print("STEP 2: Creating Enrichment Template")
    print("="*60)
    
    from enrich_problems import create_enrichment_file, print_ontology
    
    # Load scraped problems
    with open('all_scraped_problems.json', 'r') as f:
        problems = json.load(f)
    
    # Create enrichment file
    create_enrichment_file(problems, 'problems_to_enrich.json')
    
    print("\n📝 Next Steps:")
    print("   1. Open 'problems_to_enrich.json'")
    print("   2. Fill in the enrichment fields for each problem:")
    print("      - primary_concept")
    print("      - secondary_concepts")
    print("      - pattern_type")
    print("      - core_template")
    print("      - when_to_use")
    print("      - when_not_to_use")
    print("      - time_complexity")
    print("      - space_complexity")
    print("      - common_traps")
    print("      - concept_dependencies")
    print("   3. Save as 'problems_enriched.json'")
    print("   4. Run step 3 to insert into database")
    
    print("\n📚 Reference ontology:")
    print_ontology()


def step3_insert_to_database():
    """Step 3: Insert enriched problems to database"""
    print("\n" + "="*60)
    print("STEP 3: Inserting to Database")
    print("="*60)
    
    # Check if enriched file exists
    if not os.path.exists('problems_enriched.json'):
        print("❌ Error: problems_enriched.json not found")
        print("   Please complete the enrichment step first")
        return
    
    # Check environment variables
    required_env = ['OPENAI_API_KEY']
    missing = [var for var in required_env if not os.getenv(var)]
    
    if missing:
        print(f"❌ Error: Missing environment variables: {', '.join(missing)}")
        print("\nSet them with:")
        for var in missing:
            print(f"   export {var}='your-value-here'")
        return
    
    # Run insertion
    from insert_to_db import main as insert_main
    insert_main()


def main():
    """Main orchestration"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║          DSA Problem Scraper & Enrichment Pipeline        ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    if len(sys.argv) < 2:
        print("Usage: python run_pipeline.py [step]")
        print("\nSteps:")
        print("  1 - Scrape problems from LeetCode and Codeforces")
        print("  2 - Create enrichment template")
        print("  3 - Insert enriched problems to database")
        print("  all - Run all steps (requires manual enrichment between 2 and 3)")
        sys.exit(1)
    
    step = sys.argv[1]
    
    if step == '1' or step == 'all':
        step1_scrape_problems()
    
    if step == '2' or step == 'all':
        step2_create_enrichment_template()
        
        if step == 'all':
            print("\n⏸️  Pipeline paused for manual enrichment")
            print("   After enriching, run: python run_pipeline.py 3")
            return
    
    if step == '3':
        step3_insert_to_database()
    
    print("\n✅ Pipeline step completed!")


if __name__ == "__main__":
    main()
