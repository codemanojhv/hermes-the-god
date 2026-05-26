#!/usr/bin/env python3
"""
Interview Question Generator - Generate company-specific questions
Usage: python interview_qgen.py --company "Google" --role "SDE"
"""
import sys, json, argparse
from urllib.request import urlopen, Request

QUESTIONS_DB = {
    "general": [
        "Tell me about yourself",
        "Why do you want to work here?",
        "Where do you see yourself in 5 years?",
        "Tell me about a time you faced a challenge",
        "Why should we hire you?",
        "What's your biggest weakness?",
        "Describe a project you're proud of",
        "How do you handle pressure/deadlines?",
        "Tell me about a time you worked in a team",
        "What do you know about our company?"
    ],
    "technical_python": [
        "Explain list vs tuple vs set",
        "What is __init__ in Python?",
        "How does garbage collection work in Python?",
        "Explain decorators with an example",
        "What is the GIL?",
        "How do you handle exceptions?",
        "Explain map, filter, reduce",
        "What is a generator?",
        "Difference between deep and shallow copy",
        "Explain multithreading vs multiprocessing"
    ],
    "technical_dsa": [
        "Reverse a linked list",
        "Find if a string is palindrome",
        "Two sum problem",
        "Binary search implementation",
        "Merge two sorted arrays",
        "Find duplicates in array",
        "Level order traversal of tree",
        "Longest substring without repeating chars",
        "Check if tree is balanced",
        "LRU cache implementation"
    ]
}

def generate(company, role):
    print(f"\n{'='*60}")
    print(f"🎯 {company} - {role} Interview Questions")
    print(f"{'='*60}")
    print(f"\n📋 GENERAL QUESTIONS:")
    for i, q in enumerate(QUESTIONS_DB["general"], 1):
        print(f"  {i}. {q}")
    print(f"\n💻 TECHNICAL (Python):")
    for i, q in enumerate(QUESTIONS_DB["technical_python"], 1):
        print(f"  {i}. {q}")
    print(f"\n🧮 TECHNICAL (DSA):")
    for i, q in enumerate(QUESTIONS_DB["technical_dsa"], 1):
        print(f"  {i}. {q}")
    
    print(f"\n{'='*60}")
    print(f"💡 TIP: Practice with STAR format")
    print(f"    Situation → Task → Action → Result")
    print(f"{'='*60}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate interview questions')
    parser.add_argument('--company', default='Any', help='Company name')
    parser.add_argument('--role', default='SDE', help='Role')
    args = parser.parse_args()
    generate(args.company, args.role)