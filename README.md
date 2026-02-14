# DSA Problem Scraper & RAG System

A system to scrape algorithmic problems from LeetCode and Codeforces, enrich them with learning-focused metadata, and store them in a PostgreSQL database with vector embeddings for RAG-based retrieval.

## 🎯 Project Goals

- Scrape 50 high-quality DSA problems from multiple platforms
- Enrich problems with pedagogical metadata (patterns, templates, common traps)
- Generate embeddings for semantic search
- Build foundation for personalized problem recommendation system

## 📋 Prerequisites

1. **Python 3.8+**
2. **PostgreSQL with pgvector extension**
3. **OpenAI API Key** (for generating embeddings)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or create the project directory
cd dsa_rag

# Install dependencies
pip install -r requirements.txt
```

### 2. Set Up PostgreSQL with pgvector

```bash
# Install PostgreSQL (if not already installed)
# On Ubuntu:
sudo apt-get install postgresql postgresql-contrib

# Install pgvector
sudo apt-get install postgresql-server-dev-all
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install

# Create database
sudo -u postgres createdb dsa_problems

# Enable pgvector extension
sudo -u postgres psql -d dsa_problems -c "CREATE EXTENSION vector;"
```

### 3. Configure Environment

```bash
# Copy template
cp .env.template .env

# Edit .env and add your credentials
nano .env
```

Required variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`: PostgreSQL credentials

### 4. Run the Pipeline

#### Step 1: Scrape Problems

```bash
python run_pipeline.py 1
```

This will:
- Scrape 25 problems from LeetCode
- Scrape 25 problems from Codeforces
- Save to `all_scraped_problems.json`

**Output files:**
- `leetcode_problems.json`
- `codeforces_problems.json`
- `all_scraped_problems.json`

#### Step 2: Create Enrichment Template

```bash
python run_pipeline.py 2
```

This creates `problems_to_enrich.json` with empty enrichment fields.

#### Step 3: Manual Enrichment (CRITICAL)

Open `problems_to_enrich.json` and fill in these fields for each problem:

**Required Fields:**
- `primary_concept`: Main data structure/algorithm (e.g., "Hash Tables", "Dynamic Programming")
- `secondary_concepts`: Supporting concepts (array: ["Arrays", "Two Pointers"])
- `pattern_type`: Specific pattern (e.g., "Sliding Window", "DFS")
- `core_template`: Code template or pseudocode showing the pattern
- `when_to_use`: When this approach applies
- `when_not_to_use`: When to avoid this approach
- `time_complexity`: Big O notation (e.g., "O(n)")
- `space_complexity`: Big O notation (e.g., "O(1)")
- `common_traps`: Common mistakes/pitfalls
- `concept_dependencies`: Prerequisites (array: ["Arrays", "Recursion"])

**Use the ontology provided in the output for consistency.**

**Save enriched problems as `problems_enriched.json`**

#### Step 4: Insert to Database

```bash
python run_pipeline.py 3
```

This will:
- Create database tables
- Generate embeddings for each problem
- Insert all enriched problems
- Display statistics

## 📁 File Structure

```
dsa_rag/
├── run_pipeline.py              # Main orchestration script
├── scrape_leetcode.py           # LeetCode scraper
├── scrape_codeforces.py         # Codeforces scraper
├── enrich_problems.py           # Enrichment helper & ontology
├── insert_to_db.py              # Database insertion with embeddings
├── schema.sql                   # PostgreSQL schema
├── requirements.txt             # Python dependencies
├── .env.template                # Environment template
├── README.md                    # This file
│
├── leetcode_problems.json       # Scraped LeetCode problems
├── codeforces_problems.json     # Scraped Codeforces problems
├── all_scraped_problems.json    # Combined scraped problems
├── problems_to_enrich.json      # Template for enrichment
└── problems_enriched.json       # Final enriched problems (you create this)
```

## 🗂️ Database Schema

```sql
CREATE TABLE problems (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    platform TEXT NOT NULL,
    url TEXT UNIQUE NOT NULL,
    problem_description TEXT,
    
    -- Core categorization
    primary_concept TEXT,
    secondary_concepts TEXT[],
    difficulty TEXT,
    pattern_type TEXT,
    
    -- Learning metadata
    core_template TEXT,
    when_to_use TEXT,
    when_not_to_use TEXT,
    time_complexity TEXT,
    space_complexity TEXT,
    common_traps TEXT,
    concept_dependencies TEXT[],
    
    -- Additional metadata
    tags TEXT[],
    acceptance_rate DECIMAL,
    likes INTEGER,
    dislikes INTEGER,
    
    -- Embeddings for RAG
    embedding VECTOR(1536),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🧠 Ontology Reference

### Primary Concepts
Arrays, Strings, Linked Lists, Stacks, Queues, Hash Tables, Trees, Graphs, Heaps, Tries, Dynamic Programming, Greedy Algorithms, Backtracking, Divide and Conquer, Binary Search, Sorting, Bit Manipulation, Math, Two Pointers, Sliding Window

### Pattern Types
Two Pointers, Fast & Slow Pointers, Sliding Window, Merge Intervals, Cyclic Sort, In-place Reversal of Linked List, BFS/Level Order Traversal, DFS, Binary Search, Top K Elements, K-way Merge, Topological Sort, Backtracking, Subsets/Permutations, 0/1 Knapsack, Unbounded Knapsack, Fibonacci, Palindrome, LCS/LCSubstring, Kadane's Algorithm, Union Find, Monotonic Stack/Queue

## 💡 Example Enrichment

```json
{
  "title": "Two Sum",
  "platform": "LeetCode",
  "url": "https://leetcode.com/problems/two-sum/",
  "difficulty": "Easy",
  "primary_concept": "Hash Tables",
  "secondary_concepts": ["Arrays"],
  "pattern_type": "Hash Map Lookup",
  "core_template": "seen = {}\nfor i, num in enumerate(nums):\n    complement = target - num\n    if complement in seen:\n        return [seen[complement], i]\n    seen[num] = i",
  "when_to_use": "When you need to find pairs with a specific sum or complement relationship. Works when you can trade space for time.",
  "when_not_to_use": "When input is sorted (use two pointers instead). When you need all pairs (not just one).",
  "time_complexity": "O(n)",
  "space_complexity": "O(n)",
  "common_traps": "Forgetting to check if complement exists. Using the same element twice. Not handling duplicates.",
  "concept_dependencies": ["Arrays", "Hash Tables"]
}
```

## 🔍 Querying the Database

```python
import psycopg2
from pgvector.psycopg2 import register_vector

conn = psycopg2.connect(database="dsa_problems", ...)
register_vector(conn)

# Find similar problems
cursor = conn.cursor()
cursor.execute("""
    SELECT title, platform, primary_concept
    FROM problems
    ORDER BY embedding <-> %s
    LIMIT 5
""", (query_embedding,))
```

## 🎯 Next Steps (V1+)

1. **RAG Query Interface**: Build semantic search over problems
2. **Personalization**: Track user progress and preferences
3. **Problem Recommendations**: ML-based problem suggestions
4. **More Platforms**: Add GFG, CodeChef scrapers
5. **Auto-enrichment**: Use LLMs to help with enrichment
6. **Web Interface**: Simple UI for querying and browsing

## 📝 Notes

### Legal Considerations
- LeetCode: Using GraphQL API (undocumented but publicly accessible)
- Codeforces: Using official API (documented and approved)
- Always respect robots.txt and rate limits
- For production, consider official partnerships

### Embedding Costs
- Using OpenAI `text-embedding-3-small`
- ~50 problems × ~500 tokens each = ~25,000 tokens
- Cost: ~$0.001 (very cheap)

### Database Size
- 50 problems with embeddings: ~5-10 MB
- Scales linearly; 10,000 problems: ~1-2 GB

## 🤝 Contributing

This is a personal project, but ideas welcome! Key areas:
- Better enrichment templates
- More comprehensive ontology
- Additional platform scrapers
- Auto-enrichment with LLMs

## 📄 License

Personal project - use as you wish!

## ⚠️ Troubleshooting

**Q: Scraper returns no problems**
- Check network connectivity
- Verify API endpoints haven't changed
- Check rate limits

**Q: Database connection fails**
- Verify PostgreSQL is running
- Check credentials in .env
- Ensure database exists and pgvector is installed

**Q: Embedding generation fails**
- Verify OPENAI_API_KEY is set
- Check API quota/credits
- Ensure internet connectivity

**Q: Import errors**
- Run `pip install -r requirements.txt`
- Check Python version (3.8+)

## 📧 Contact

For questions about this project, feel free to open an issue or reach out!

---

Built with ❤️ for helping developers master algorithms
