"""
LeetCode Problem Scraper
Uses LeetCode's GraphQL API
"""

import requests
import json
import time
from typing import List, Dict, Optional

class LeetCodeScraper:
    def __init__(self):
        self.api_url = "https://leetcode.com/graphql"
        self.problem_base = "https://leetcode.com/problems"
        
    def get_problems(self, limit: int = 50, skip: int = 0) -> List[Dict]:
        """
        Fetch problems from LeetCode GraphQL API
        """
        query = """
        query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
          problemsetQuestionList: questionList(
            categorySlug: $categorySlug
            limit: $limit
            skip: $skip
            filters: $filters
          ) {
            total: totalNum
            questions: data {
              acRate
              difficulty
              freqBar
              frontendQuestionId: questionFrontendId
              isFavor
              paidOnly: isPaidOnly
              status
              title
              titleSlug
              topicTags {
                name
                id
                slug
              }
              hasSolution
              hasVideoSolution
            }
          }
        }
        """
        
        variables = {
            "categorySlug": "",
            "skip": skip,
            "limit": limit,
            "filters": {}
        }
        
        try:
            response = requests.post(
                self.api_url,
                json={"query": query, "variables": variables},
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            data = response.json()
            
            if 'data' not in data or 'problemsetQuestionList' not in data['data']:
                print(f"Unexpected response: {data}")
                return []
            
            questions = data['data']['problemsetQuestionList']['questions']
            return self._format_problems(questions)
            
        except Exception as e:
            print(f"Error fetching LeetCode problems: {e}")
            return []
    
    def _format_problems(self, questions: List[Dict]) -> List[Dict]:
        """Format problems into our schema"""
        formatted = []
        
        for q in questions:
            try:
                # Skip paid-only problems
                if q.get('paidOnly'):
                    continue
                
                formatted_problem = {
                    'title': q['title'],
                    'platform': 'LeetCode',
                    'url': f"{self.problem_base}/{q['titleSlug']}/",
                    'problem_description': None,  # Would need additional API call
                    'difficulty': q['difficulty'],
                    'tags': [tag['name'] for tag in q.get('topicTags', [])],
                    'acceptance_rate': round(q.get('acRate', 0), 2),
                    'likes': None,  # Not in this endpoint
                    'dislikes': None,
                    'metadata': {
                        'question_id': q['frontendQuestionId'],
                        'slug': q['titleSlug'],
                        'has_solution': q.get('hasSolution', False),
                        'has_video_solution': q.get('hasVideoSolution', False),
                        'frequency': q.get('freqBar')
                    }
                }
                formatted.append(formatted_problem)
                
            except Exception as e:
                print(f"Error formatting problem: {e}")
                continue
                
        return formatted
    
    def get_curated_problems(self, count: int = 25) -> List[Dict]:
        """
        Get a curated diverse set of LeetCode problems
        """
        # Fetch more than needed to allow filtering
        all_problems = self.get_problems(limit=200)
        
        # Filter and categorize
        categorized = {
            'Easy': [],
            'Medium': [],
            'Hard': []
        }
        
        for problem in all_problems:
            diff = problem['difficulty']
            if diff in categorized:
                categorized[diff].append(problem)
        
        # Get diverse problem types
        curated = []
        
        # Target distribution: 40% Easy, 40% Medium, 20% Hard
        easy_count = int(count * 0.4)
        medium_count = int(count * 0.4)
        hard_count = count - easy_count - medium_count
        
        # Helper to get diverse problems by tags
        def get_diverse_by_tags(problems: List[Dict], target: int) -> List[Dict]:
            selected = []
            used_tags = set()
            
            # First pass: get problems with unique primary tags
            for p in problems:
                if len(selected) >= target:
                    break
                tags = set(p['tags'])
                if not tags.intersection(used_tags):
                    selected.append(p)
                    used_tags.update(tags)
            
            # Second pass: fill remaining
            for p in problems:
                if len(selected) >= target:
                    break
                if p not in selected:
                    selected.append(p)
            
            return selected[:target]
        
        curated.extend(get_diverse_by_tags(categorized['Easy'], easy_count))
        curated.extend(get_diverse_by_tags(categorized['Medium'], medium_count))
        curated.extend(get_diverse_by_tags(categorized['Hard'], hard_count))
        
        return curated[:count]


if __name__ == "__main__":
    scraper = LeetCodeScraper()
    
    # Get 25 curated problems
    problems = scraper.get_curated_problems(count=25)
    
    print(f"\nFetched {len(problems)} problems from LeetCode")
    
    # Save to JSON
    with open('leetcode_problems.json', 'w') as f:
        json.dump(problems, f, indent=2)
    
    print("Saved to leetcode_problems.json")
    
    # Print sample
    if problems:
        print("\nSample problem:")
        print(json.dumps(problems[0], indent=2))
        
        # Print distribution
        diff_dist = {}
        for p in problems:
            diff = p['difficulty']
            diff_dist[diff] = diff_dist.get(diff, 0) + 1
        
        print(f"\nDifficulty distribution: {diff_dist}")
