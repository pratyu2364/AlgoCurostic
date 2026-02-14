"""
Problem Enrichment Helper
Helps add learning-focused metadata to scraped problems
"""

import json
from typing import Dict, List

ENRICHMENT_TEMPLATE = {
    'primary_concept': '',  # e.g., "Dynamic Programming", "Binary Search"
    'secondary_concepts': [],  # e.g., ["Sliding Window", "Hash Map"]
    'pattern_type': '',  # e.g., "Two Pointers", "DFS/BFS", "Kadane's Algorithm"
    'core_template': '',  # Code template or pseudocode
    'when_to_use': '',  # When this approach applies
    'when_not_to_use': '',  # When to avoid this approach
    'time_complexity': '',  # e.g., "O(n log n)"
    'space_complexity': '',  # e.g., "O(n)"
    'common_traps': '',  # Common mistakes/pitfalls
    'concept_dependencies': []  # Pre-requisites, e.g., ["Arrays", "Recursion"]
}

# Pre-defined ontology for consistency
ONTOLOGY = {
    'primary_concepts': [
        'Arrays',
        'Strings',
        'Linked Lists',
        'Stacks',
        'Queues',
        'Hash Tables',
        'Trees',
        'Graphs',
        'Heaps',
        'Tries',
        'Dynamic Programming',
        'Greedy Algorithms',
        'Backtracking',
        'Divide and Conquer',
        'Binary Search',
        'Sorting',
        'Bit Manipulation',
        'Math',
        'Two Pointers',
        'Sliding Window'
    ],
    
    'pattern_types': [
        'Two Pointers',
        'Fast & Slow Pointers',
        'Sliding Window',
        'Merge Intervals',
        'Cyclic Sort',
        'In-place Reversal of Linked List',
        'BFS/Level Order Traversal',
        'DFS',
        'Binary Search',
        'Top K Elements',
        'K-way Merge',
        'Topological Sort',
        'Backtracking',
        'Subsets/Permutations',
        '0/1 Knapsack',
        'Unbounded Knapsack',
        'Fibonacci',
        'Palindrome',
        'Longest Common Substring/Subsequence',
        'Kadane\'s Algorithm',
        'Union Find',
        'Monotonic Stack/Queue'
    ],
    
    'difficulty_levels': [
        'Easy',
        'Medium',
        'Hard',
        'Expert'
    ]
}

# Example enriched problems for reference
EXAMPLE_ENRICHMENTS = {
    'Two Sum': {
        'primary_concept': 'Hash Tables',
        'secondary_concepts': ['Arrays'],
        'pattern_type': 'Hash Map Lookup',
        'core_template': '''
# Pattern: Use hash map to store complements
seen = {}
for i, num in enumerate(nums):
    complement = target - num
    if complement in seen:
        return [seen[complement], i]
    seen[num] = i
        ''',
        'when_to_use': 'When you need to find pairs with a specific sum or complement relationship. Works when you can trade space for time.',
        'when_not_to_use': 'When input is sorted (use two pointers instead). When you need all pairs (not just one). When space is heavily constrained.',
        'time_complexity': 'O(n)',
        'space_complexity': 'O(n)',
        'common_traps': 'Forgetting to check if complement exists before accessing. Using the same element twice. Not handling duplicates correctly.',
        'concept_dependencies': ['Arrays', 'Hash Tables']
    },
    
    'Best Time to Buy and Sell Stock': {
        'primary_concept': 'Dynamic Programming',
        'secondary_concepts': ['Arrays', 'Greedy Algorithms'],
        'pattern_type': 'Kadane\'s Algorithm / Min-Max Tracking',
        'core_template': '''
# Pattern: Track minimum so far, maximize difference
min_price = float('inf')
max_profit = 0
for price in prices:
    min_price = min(min_price, price)
    max_profit = max(max_profit, price - min_price)
return max_profit
        ''',
        'when_to_use': 'When you need to find maximum difference with left element smaller than right. Single-pass optimal substructure problems.',
        'when_not_to_use': 'When you can buy/sell multiple times (different problem variant). When you need the actual indices.',
        'time_complexity': 'O(n)',
        'space_complexity': 'O(1)',
        'common_traps': 'Trying to use O(n²) nested loops. Forgetting that you must buy before you sell. Not considering empty or single-element arrays.',
        'concept_dependencies': ['Arrays', 'Greedy Algorithms']
    },
    
    'Valid Parentheses': {
        'primary_concept': 'Stacks',
        'secondary_concepts': ['Strings', 'Hash Tables'],
        'pattern_type': 'Matching Pairs with Stack',
        'core_template': '''
# Pattern: Use stack to match closing with opening
stack = []
pairs = {')': '(', '}': '{', ']': '['}
for char in s:
    if char in pairs.values():  # opening
        stack.append(char)
    elif char in pairs:  # closing
        if not stack or stack[-1] != pairs[char]:
            return False
        stack.pop()
return len(stack) == 0
        ''',
        'when_to_use': 'Matching/balancing problems with nested structures. LIFO (Last In First Out) relationships.',
        'when_not_to_use': 'When order doesn\'t matter. When you need random access to elements.',
        'time_complexity': 'O(n)',
        'space_complexity': 'O(n)',
        'common_traps': 'Not checking if stack is empty before popping. Forgetting to check if stack is empty at the end. Not handling edge cases like empty string.',
        'concept_dependencies': ['Stacks', 'Hash Tables']
    }
}


def create_enrichment_file(problems: List[Dict], output_file: str = 'problems_to_enrich.json'):
    """
    Create a JSON file with problems ready for manual enrichment
    """
    enrichment_data = []
    
    for problem in problems:
        enriched = {
            **problem,
            **ENRICHMENT_TEMPLATE.copy(),
            'enrichment_status': 'pending'
        }
        enrichment_data.append(enriched)
    
    with open(output_file, 'w') as f:
        json.dump(enrichment_data, f, indent=2)
    
    print(f"Created enrichment file: {output_file}")
    print(f"Contains {len(enrichment_data)} problems to enrich")
    print("\nOntology reference:")
    print(json.dumps(ONTOLOGY, indent=2))
    

def validate_enrichment(problem: Dict) -> List[str]:
    """
    Validate that enrichment follows ontology
    """
    errors = []
    
    # Check primary concept
    if problem.get('primary_concept') not in ONTOLOGY['primary_concepts']:
        errors.append(f"Invalid primary_concept: {problem.get('primary_concept')}")
    
    # Check difficulty
    if problem.get('difficulty') not in ONTOLOGY['difficulty_levels']:
        errors.append(f"Invalid difficulty: {problem.get('difficulty')}")
    
    # Check required fields
    required = ['primary_concept', 'pattern_type', 'time_complexity', 'space_complexity']
    for field in required:
        if not problem.get(field):
            errors.append(f"Missing required field: {field}")
    
    return errors


def print_ontology():
    """Print the ontology for reference"""
    print("\n=== DSA PROBLEM ONTOLOGY ===\n")
    print(json.dumps(ONTOLOGY, indent=2))
    print("\n=== EXAMPLE ENRICHMENTS ===\n")
    for title, enrichment in EXAMPLE_ENRICHMENTS.items():
        print(f"\n{title}:")
        print(json.dumps(enrichment, indent=2))


if __name__ == "__main__":
    # Print ontology for reference
    print_ontology()
    
    # Example: Load scraped problems and create enrichment file
    try:
        # Combine LeetCode and Codeforces problems
        problems = []
        
        try:
            with open('leetcode_problems.json', 'r') as f:
                problems.extend(json.load(f))
        except FileNotFoundError:
            print("leetcode_problems.json not found")
        
        try:
            with open('codeforces_problems.json', 'r') as f:
                problems.extend(json.load(f))
        except FileNotFoundError:
            print("codeforces_problems.json not found")
        
        if problems:
            create_enrichment_file(problems[:50])  # Limit to 50
        else:
            print("\nNo scraped problems found. Run scrapers first.")
            
    except Exception as e:
        print(f"Error: {e}")
