"""
Simple Query Interface for DSA Problem RAG System
Demonstrates how to query the database for similar problems
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from typing import List, Dict
import json

class ProblemRAG:
    def __init__(self, db_config: Dict):
        """Initialize RAG system with database and OpenAI client"""
        self.conn = psycopg2.connect(**db_config, cursor_factory=RealDictCursor)
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for user query"""
        response = self.openai_client.embeddings.create(
            input=query,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding
    
    def semantic_search(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Find problems semantically similar to query using vector similarity
        """
        query_embedding = self.generate_query_embedding(query)
        
        search_query = """
        SELECT 
            id,
            title,
            platform,
            url,
            difficulty,
            primary_concept,
            secondary_concepts,
            pattern_type,
            when_to_use,
            time_complexity,
            space_complexity,
            1 - (embedding <=> %s::vector) as similarity
        FROM problems
        WHERE primary_concept IS NOT NULL
        ORDER BY embedding <=> %s::vector
        LIMIT %s
        """
        
        cursor = self.conn.cursor()
        cursor.execute(search_query, (query_embedding, query_embedding, limit))
        results = cursor.fetchall()
        
        return [dict(row) for row in results]
    
    def filter_by_concept(self, concept: str, limit: int = 10) -> List[Dict]:
        """Filter problems by primary concept"""
        query = """
        SELECT 
            title, platform, url, difficulty, 
            primary_concept, pattern_type,
            time_complexity, space_complexity
        FROM problems
        WHERE primary_concept ILIKE %s
        ORDER BY difficulty, title
        LIMIT %s
        """
        
        cursor = self.conn.cursor()
        cursor.execute(query, (f'%{concept}%', limit))
        results = cursor.fetchall()
        
        return [dict(row) for row in results]
    
    def filter_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get problems by difficulty level"""
        query = """
        SELECT 
            title, platform, primary_concept, 
            pattern_type, url
        FROM problems
        WHERE difficulty = %s
        ORDER BY primary_concept, title
        """
        
        cursor = self.conn.cursor()
        cursor.execute(query, (difficulty,))
        results = cursor.fetchall()
        
        return [dict(row) for row in results]
    
    def get_learning_path(self, start_concept: str, end_concept: str) -> List[Dict]:
        """
        Get a learning path from one concept to another
        Based on concept dependencies
        """
        # This is a simplified version
        # In production, you'd build a proper dependency graph
        
        query = """
        SELECT DISTINCT
            title, platform, url,
            primary_concept, concept_dependencies,
            difficulty, pattern_type
        FROM problems
        WHERE 
            primary_concept = %s 
            OR %s = ANY(concept_dependencies)
            OR primary_concept = %s
        ORDER BY 
            CASE difficulty
                WHEN 'Easy' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Hard' THEN 3
                ELSE 4
            END,
            primary_concept
        """
        
        cursor = self.conn.cursor()
        cursor.execute(query, (start_concept, start_concept, end_concept))
        results = cursor.fetchall()
        
        return [dict(row) for row in results]
    
    def get_problem_stats(self) -> Dict:
        """Get statistics about the problem database"""
        stats = {}
        
        cursor = self.conn.cursor()
        
        # Total problems
        cursor.execute("SELECT COUNT(*) as total FROM problems")
        stats['total_problems'] = cursor.fetchone()['total']
        
        # By difficulty
        cursor.execute("""
            SELECT difficulty, COUNT(*) as count
            FROM problems
            GROUP BY difficulty
            ORDER BY 
                CASE difficulty
                    WHEN 'Easy' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Hard' THEN 3
                    ELSE 4
                END
        """)
        stats['by_difficulty'] = {row['difficulty']: row['count'] 
                                  for row in cursor.fetchall()}
        
        # By concept
        cursor.execute("""
            SELECT primary_concept, COUNT(*) as count
            FROM problems
            WHERE primary_concept IS NOT NULL
            GROUP BY primary_concept
            ORDER BY count DESC
            LIMIT 10
        """)
        stats['top_concepts'] = {row['primary_concept']: row['count'] 
                                for row in cursor.fetchall()}
        
        # By platform
        cursor.execute("""
            SELECT platform, COUNT(*) as count
            FROM problems
            GROUP BY platform
        """)
        stats['by_platform'] = {row['platform']: row['count'] 
                               for row in cursor.fetchall()}
        
        return stats
    
    def recommend_next_problem(self, user_solved: List[str], 
                               difficulty_preference: str = None) -> List[Dict]:
        """
        Recommend next problems based on what user has solved
        This is a simple version - production would use ML
        """
        # Get concepts the user has practiced
        if not user_solved:
            # If no history, recommend easy fundamental problems
            return self.filter_by_difficulty('Easy')[:5]
        
        # Find what concepts user has practiced
        concept_query = """
        SELECT DISTINCT primary_concept, secondary_concepts
        FROM problems
        WHERE title = ANY(%s)
        """
        
        cursor = self.conn.cursor()
        cursor.execute(concept_query, (user_solved,))
        results = cursor.fetchall()
        
        practiced_concepts = set()
        for row in results:
            practiced_concepts.add(row['primary_concept'])
            if row['secondary_concepts']:
                practiced_concepts.update(row['secondary_concepts'])
        
        # Find problems that build on these concepts but aren't solved
        recommend_query = """
        SELECT 
            title, platform, url, difficulty,
            primary_concept, pattern_type,
            time_complexity, space_complexity
        FROM problems
        WHERE 
            title != ALL(%s)
            AND (
                primary_concept = ANY(%s)
                OR secondary_concepts && %s
            )
            """ + (f"AND difficulty = '{difficulty_preference}'" 
                   if difficulty_preference else "") + """
        ORDER BY 
            CASE difficulty
                WHEN 'Easy' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Hard' THEN 3
                ELSE 4
            END,
            RANDOM()
        LIMIT 5
        """
        
        cursor.execute(recommend_query, 
                      (user_solved, list(practiced_concepts), list(practiced_concepts)))
        results = cursor.fetchall()
        
        return [dict(row) for row in results]
    
    def close(self):
        """Close database connection"""
        self.conn.close()


def demo_queries():
    """Demonstrate various query capabilities"""
    
    # Database configuration
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'database': os.getenv('DB_NAME', 'dsa_problems'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres'),
        'port': os.getenv('DB_PORT', 5432)
    }
    
    if not os.getenv('OPENAI_API_KEY'):
        print("Warning: OPENAI_API_KEY not set. Semantic search will not work.")
        print("Set it with: export OPENAI_API_KEY='your-key-here'")
    
    rag = ProblemRAG(db_config)
    
    print("="*60)
    print("DSA PROBLEM RAG SYSTEM - DEMO QUERIES")
    print("="*60)
    
    # 1. Database Statistics
    print("\n1. DATABASE STATISTICS")
    print("-" * 60)
    stats = rag.get_problem_stats()
    print(json.dumps(stats, indent=2))
    
    # 2. Semantic Search
    if os.getenv('OPENAI_API_KEY'):
        print("\n2. SEMANTIC SEARCH: 'How to find pairs in an array?'")
        print("-" * 60)
        results = rag.semantic_search("How to find pairs in an array?", limit=3)
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']} ({result['platform']}) - {result['difficulty']}")
            print(f"   Concept: {result['primary_concept']}")
            print(f"   Pattern: {result['pattern_type']}")
            print(f"   Similarity: {result['similarity']:.3f}")
            print(f"   URL: {result['url']}")
    
    # 3. Filter by Concept
    print("\n3. FILTER BY CONCEPT: 'Hash Tables'")
    print("-" * 60)
    hash_problems = rag.filter_by_concept('Hash Tables', limit=5)
    for i, problem in enumerate(hash_problems, 1):
        print(f"{i}. {problem['title']} - {problem['difficulty']}")
        print(f"   {problem['time_complexity']} time, {problem['space_complexity']} space")
    
    # 4. Filter by Difficulty
    print("\n4. FILTER BY DIFFICULTY: 'Easy'")
    print("-" * 60)
    easy_problems = rag.filter_by_difficulty('Easy')
    for i, problem in enumerate(easy_problems[:5], 1):
        print(f"{i}. {problem['title']} - {problem['primary_concept']}")
    
    # 5. Learning Path
    print("\n5. LEARNING PATH: Arrays -> Dynamic Programming")
    print("-" * 60)
    path = rag.get_learning_path('Arrays', 'Dynamic Programming')
    for i, problem in enumerate(path[:5], 1):
        print(f"{i}. {problem['title']} - {problem['primary_concept']}")
        if problem['concept_dependencies']:
            print(f"   Prerequisites: {', '.join(problem['concept_dependencies'])}")
    
    # 6. Recommendations
    print("\n6. RECOMMENDATIONS (User solved: Two Sum, Binary Search)")
    print("-" * 60)
    recommendations = rag.recommend_next_problem(
        user_solved=['Two Sum', 'Binary Search'],
        difficulty_preference='Medium'
    )
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec['title']} - {rec['difficulty']}")
        print(f"   Concept: {rec['primary_concept']}")
        print(f"   Pattern: {rec['pattern_type']}")
    
    rag.close()
    print("\n" + "="*60)


if __name__ == "__main__":
    try:
        demo_queries()
    except psycopg2.OperationalError as e:
        print(f"Database connection error: {e}")
        print("\nMake sure:")
        print("1. PostgreSQL is running")
        print("2. Database 'dsa_problems' exists")
        print("3. Environment variables are set correctly")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
