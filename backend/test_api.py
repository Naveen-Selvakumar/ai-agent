#!/usr/bin/env python3
"""
Test script for the Code Mentor Agent API
"""

import requests
import json
from typing import Dict, Any

API_BASE = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_hint():
    """Test hint endpoint"""
    print("\nTesting hint endpoint...")
    
    sample_request = {
        "problem": {
            "title": "Two Sum",
            "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
            "difficulty": "Easy",
            "tags": ["Array", "Hash Table"],
            "examples": [],
            "constraints": "",
            "url": "https://leetcode.com/problems/two-sum/"
        },
        "code": "",
        "hint_type": "concept",
        "preferences": {
            "language": "python",
            "tone": "encouraging",
            "spoiler_level": "minimal",
            "weak_topics": []
        }
    }
    
    try:
        response = requests.post(f"{API_BASE}/hint", json=sample_request)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Hint: {result['hint'][:200]}...")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_analyze():
    """Test analyze endpoint"""
    print("\nTesting analyze endpoint...")
    
    sample_request = {
        "problem": {
            "title": "Binary Tree Inorder Traversal",
            "description": "Given the root of a binary tree, return the inorder traversal of its nodes' values.",
            "difficulty": "Easy",
            "tags": ["Stack", "Tree", "Depth-First Search", "Binary Tree"],
            "examples": [],
            "constraints": "",
            "url": "https://leetcode.com/problems/binary-tree-inorder-traversal/"
        },
        "preferences": {
            "language": "python",
            "tone": "professional",
            "spoiler_level": "moderate",
            "weak_topics": ["tree traversal"]
        }
    }
    
    try:
        response = requests.post(f"{API_BASE}/analyze", json=sample_request)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Analysis: {result['analysis'][:200]}...")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_explain():
    """Test explain endpoint"""
    print("\nTesting explain endpoint...")
    
    sample_request = {
        "problem": {
            "title": "Two Sum",
            "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
            "difficulty": "Easy",
            "tags": ["Array", "Hash Table"],
            "examples": [],
            "constraints": "",
            "url": "https://leetcode.com/problems/two-sum/"
        },
        "code": """
def twoSum(nums, target):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []
        """,
        "preferences": {
            "language": "python",
            "tone": "encouraging",
            "spoiler_level": "detailed",
            "weak_topics": []
        }
    }
    
    try:
        response = requests.post(f"{API_BASE}/explain", json=sample_request)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Explanation: {result['explanation'][:200]}...")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Run all tests"""
    print("Code Mentor Agent API Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Hint Generation", test_hint),
        ("Problem Analysis", test_analyze),
        ("Code Explanation", test_explain)
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))
    
    print("\n" + "=" * 50)
    print("Test Results:")
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    print(f"\nOverall: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")

if __name__ == "__main__":
    main()
