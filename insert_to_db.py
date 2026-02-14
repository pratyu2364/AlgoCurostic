"""
Database Insertion Script
Generates embeddings and stores enriched problems in PostgreSQL
"""

import json
import psycopg2
from psycopg2.extras import execute_values
import os
from typing import List, Dict
from openai import OpenAI

class ProblemDatabase:
    def __init__(self, db_config: Dict):
        """
        Initialize database connection
        
        db_config should contain: host, database, user, password, port
        """
        self.conn = psycopg2.connect(**db_config)
        self.cursor = self.conn.cursor()
        
        # Initialize OpenAI for embeddings
        # Set OPENAI_API_KEY environment variable
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
    def create_tables(self, schema_file: str = 'schema.sql'):
        """Execute schema SQL file"""
        with open(schema_file, 'r') as f:
            schema_sql = f.read()
        
        self.cursor.execute(schema_sql)
        self.conn.commit()
        print("Database tables created successfully")
    
    def generate_embedding(self, problem: Dict) -> List[float]:
        """
        Generate embedding for a problem using OpenAI
        Combines multiple fields for rich representation
        """
        # Create rich text representation
        text_parts = [
            f"Title: {problem['title']}",
            f"Platform: {problem['platform']}",
            f"Difficulty: {problem['difficulty']}",
        ]
        
        if problem.get('primary_concept'):
            text_parts.append(f"Primary Concept: {problem['primary_concept']}")
        
        if problem.get('secondary_concepts'):
            text_parts.append(f"Secondary Concepts: {', '.join(problem['secondary_concepts'])}")
        
        if problem.get('pattern_type'):
            text_parts.append(f"Pattern: {problem['pattern_type']}")
        
        if problem.get('when_to_use'):
            text_parts.append(f"When to use: {problem['when_to_use']}")
        
        if problem.get('tags'):
            text_parts.append(f"Tags: {', '.join(problem['tags'])}")
        
        if problem.get('common_traps'):
            text_parts.append(f"Common traps: {problem['common_traps']}")
        
        text = "\n".join(text_parts)
        
        # Generate embedding
        response = self.openai_client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        
        return response.data[0].embedding
    
    def insert_problem(self, problem: Dict):
        """Insert a single problem into database"""
        
        # Generate embedding
        embedding = self.generate_embedding(problem)
        
        insert_query = """
        INSERT INTO problems (
            title, platform, url, problem_description,
            primary_concept, secondary_concepts, difficulty, pattern_type,
            core_template, when_to_use, when_not_to_use,
            time_complexity, space_complexity, common_traps,
            concept_dependencies, tags, acceptance_rate, likes, dislikes,
            embedding
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (url) DO UPDATE SET
            primary_concept = EXCLUDED.primary_concept,
            secondary_concepts = EXCLUDED.secondary_concepts,
            pattern_type = EXCLUDED.pattern_type,
            core_template = EXCLUDED.core_template,
            when_to_use = EXCLUDED.when_to_use,
            when_not_to_use = EXCLUDED.when_not_to_use,
            time_complexity = EXCLUDED.time_complexity,
            space_complexity = EXCLUDED.space_complexity,
            common_traps = EXCLUDED.common_traps,
            concept_dependencies = EXCLUDED.concept_dependencies,
            embedding = EXCLUDED.embedding,
            updated_at = CURRENT_TIMESTAMP
        """
        
        values = (
            problem['title'],
            problem['platform'],
            problem['url'],
            problem.get('problem_description'),
            problem.get('primary_concept'),
            problem.get('secondary_concepts', []),
            problem['difficulty'],
            problem.get('pattern_type'),
            problem.get('core_template'),
            problem.get('when_to_use'),
            problem.get('when_not_to_use'),
            problem.get('time_complexity'),
            problem.get('space_complexity'),
            problem.get('common_traps'),
            problem.get('concept_dependencies', []),
            problem.get('tags', []),
            problem.get('acceptance_rate'),
            problem.get('likes'),
            problem.get('dislikes'),
            embedding
        )
        
        self.cursor.execute(insert_query, values)
        self.conn.commit()
    
    def insert_problems_batch(self, problems: List[Dict], batch_size: int = 10):
        """Insert multiple problems with progress tracking"""
        total = len(problems)
        
        for i, problem in enumerate(problems, 1):
            try:
                print(f"Processing {i}/{total}: {problem['title']}")
                self.insert_problem(problem)
            except Exception as e:
                print(f"Error inserting {problem['title']}: {e}")
                continue
        
        print(f"\nSuccessfully inserted {total} problems")
    
    def get_problem_stats(self):
        """Get statistics about stored problems"""
        stats_query = """
        SELECT 
            platform,
            difficulty,
            COUNT(*) as count
        FROM problems
        GROUP BY platform, difficulty
        ORDER BY platform, difficulty
        """
        
        self.cursor.execute(stats_query)
        results = self.cursor.fetchall()
        
        print("\n=== Problem Statistics ===")
        for platform, difficulty, count in results:
            print(f"{platform} - {difficulty}: {count}")
        
        # Overall stats
        self.cursor.execute("SELECT COUNT(*) FROM problems")
        total = self.cursor.fetchone()[0]
        print(f"\nTotal problems: {total}")
        
        # Primary concepts distribution
        concept_query = """
        SELECT primary_concept, COUNT(*) as count
        FROM problems
        WHERE primary_concept IS NOT NULL
        GROUP BY primary_concept
        ORDER BY count DESC
        LIMIT 10
        """
        
        self.cursor.execute(concept_query)
        concepts = self.cursor.fetchall()
        
        print("\n=== Top Primary Concepts ===")
        for concept, count in concepts:
            print(f"{concept}: {count}")
    
    def close(self):
        """Close database connection"""
        self.cursor.close()
        self.conn.close()


def main():
    """Main execution function"""
    
    # Database configuration
    # You'll need to update these with your actual database credentials
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'database': os.getenv('DB_NAME', 'dsa_problems'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres'),
        'port': os.getenv('DB_PORT', 5432)
    }
    
    # Check for OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        print("ERROR: OPENAI_API_KEY environment variable not set")
        print("Set it with: export OPENAI_API_KEY='your-key-here'")
        return
    
    # Initialize database
    db = ProblemDatabase(db_config)
    
    # Create tables if they don't exist
    try:
        db.create_tables()
    except Exception as e:
        print(f"Note: {e}")
    
    # Load enriched problems
    try:
        with open('problems_enriched.json', 'r') as f:
            problems = json.load(f)
        
        print(f"Loaded {len(problems)} enriched problems")
        
        # Filter only enriched problems (those with primary_concept filled)
        enriched = [p for p in problems if p.get('primary_concept')]
        print(f"Found {len(enriched)} fully enriched problems")
        
        if enriched:
            # Insert into database
            db.insert_problems_batch(enriched)
            
            # Show statistics
            db.get_problem_stats()
        else:
            print("No enriched problems found. Please enrich problems first.")
            
    except FileNotFoundError:
        print("problems_enriched.json not found")
        print("Please run the scraping and enrichment steps first")
    
    finally:
        db.close()


if __name__ == "__main__":
    main()
