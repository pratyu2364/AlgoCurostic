"""
Codeforces Problem Scraper
Uses official Codeforces API
"""

import requests
import time
import json
from typing import List, Dict, Optional

class CodeforcesScraper:
    def __init__(self):
        self.api_base = "https://codeforces.com/api"
        self.problem_base = "https://codeforces.com/problemset/problem"
        
    def get_problemset(self, tags: Optional[List[str]] = None) -> List[Dict]:
        """
        Fetch problems from Codeforces API
        
        Args:
            tags: Optional list of tags to filter (e.g., ['dp', 'graphs'])
        """
        url = f"{self.api_base}/problemset.problems"
        params = {}
        if tags:
            params['tags'] = ';'.join(tags)
            
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] != 'OK':
                print(f"API Error: {data}")
                return []
                
            problems = data['result']['problems']
            problem_stats = {f"{p['contestId']}{p['index']}": p 
                           for p in data['result']['problemStatistics']}
            
            return self._format_problems(problems, problem_stats)
            
        except Exception as e:
            print(f"Error fetching Codeforces problems: {e}")
            return []
    
    def _format_problems(self, problems: List[Dict], stats: Dict) -> List[Dict]:
        """Format problems into our schema"""
        formatted = []
        
        for problem in problems:
            try:
                contest_id = problem['contestId']
                index = problem['index']
                key = f"{contest_id}{index}"
                
                # Get stats
                stat = stats.get(key, {})
                solved_count = stat.get('solvedCount', 0)
                
                formatted_problem = {
                    'title': problem['name'],
                    'platform': 'Codeforces',
                    'url': f"{self.problem_base}/{contest_id}/{index}",
                    'problem_description': None,  # Would need scraping
                    'difficulty': self._map_difficulty(problem.get('rating')),
                    'tags': problem.get('tags', []),
                    'acceptance_rate': None,  # Not directly available
                    'likes': solved_count,
                    'dislikes': None,
                    'metadata': {
                        'rating': problem.get('rating'),
                        'contest_id': contest_id,
                        'index': index,
                        'type': problem.get('type', 'PROGRAMMING')
                    }
                }
                formatted.append(formatted_problem)
                
            except Exception as e:
                print(f"Error formatting problem: {e}")
                continue
                
        return formatted
    
    def _map_difficulty(self, rating: Optional[int]) -> str:
        """Map Codeforces rating to difficulty levels"""
        if rating is None:
            return 'Unknown'
        elif rating < 1200:
            return 'Easy'
        elif rating < 1600:
            return 'Medium'
        elif rating < 2000:
            return 'Hard'
        else:
            return 'Expert'
    
    def get_curated_problems(self, count: int = 25) -> List[Dict]:
        """
        Get a curated set of problems covering different topics
        """
        # Topics to cover for a well-rounded set
        topics = [
            ['dp'],  # Dynamic Programming
            ['graphs'],  # Graph algorithms
            ['greedy'],  # Greedy
            ['trees'],  # Trees
            ['binary search'],  # Binary Search
            ['two pointers'],  # Two Pointers
            ['math'],  # Mathematics
            ['sortings'],  # Sorting
        ]
        
        all_problems = []
        problems_per_topic = max(3, count // len(topics))
        
        for topic in topics:
            print(f"Fetching {topic[0]} problems...")
            problems = self.get_problemset(tags=topic)
            
            # Sort by rating and get diverse difficulties
            problems_sorted = sorted(
                [p for p in problems if p['metadata'].get('rating')],
                key=lambda x: x['metadata']['rating']
            )
            
            # Get problems from different difficulty levels
            if len(problems_sorted) >= problems_per_topic:
                step = len(problems_sorted) // problems_per_topic
                selected = [problems_sorted[i * step] for i in range(problems_per_topic)]
                all_problems.extend(selected)
            
            time.sleep(0.5)  # Be respectful to the API
        
        # Return unique problems, limit to count
        unique_problems = {p['url']: p for p in all_problems}.values()
        return list(unique_problems)[:count]


if __name__ == "__main__":
    scraper = CodeforcesScraper()
    
    # Get 25 curated problems
    problems = scraper.get_curated_problems(count=25)
    
    print(f"\nFetched {len(problems)} problems from Codeforces")
    
    # Save to JSON for inspection
    with open('codeforces_problems.json', 'w') as f:
        json.dump(problems, f, indent=2)
    
    print("Saved to codeforces_problems.json")
    
    # Print sample
    if problems:
        print("\nSample problem:")
        print(json.dumps(problems[0], indent=2))
