#!/usr/bin/env python3
"""
Resume Score - Compare your resume against any job description
Usage: python resume_score.py --resume resume.txt --jd job_description.txt
"""
import sys, re, argparse
from collections import Counter

def extract_keywords(text):
    """Extract meaningful keywords from text."""
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                  'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
                  'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                  'would', 'could', 'should', 'may', 'might', 'shall', 'can', 'need',
                  'this', 'that', 'these', 'those', 'it', 'its', 'we', 'our', 'you',
                  'your', 'they', 'their', 'them', 'all', 'each', 'every', 'some',
                  'any', 'no', 'not', 'just', 'very', 'also', 'too', 'more', 'most'}
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    return [w for w in words if w not in stop_words]

def score_resume(resume_text, jd_text):
    resume_kw = Counter(extract_keywords(resume_text))
    jd_kw = Counter(extract_keywords(jd_text))
    
    matched = resume_kw & jd_kw
    total_jd = sum(jd_kw.values())
    matched_count = sum(matched.values())
    
    score = min(100, int((matched_count / max(total_jd, 1)) * 100))
    
    missing = [kw for kw in jd_kw if kw not in resume_kw]
    top_missing = [k for k, v in Counter(missing).most_common(20) if v > 1]
    
    return {
        'score': score,
        'matched_keywords': dict(matched.most_common(15)),
        'missing_keywords': top_missing[:15],
        'match_rate': f"{matched_count}/{total_jd}"
    }

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Score your resume against a JD')
    parser.add_argument('--resume', required=True, help='Path to resume text file')
    parser.add_argument('--jd', required=True, help='Path to job description text file')
    args = parser.parse_args()
    
    with open(args.resume) as f: resume = f.read()
    with open(args.jd) as f: jd = f.read()
    
    result = score_resume(resume, jd)
    print(f"\n{'='*50}")
    print(f"📊 ATS RESUME SCORE: {result['score']}/100")
    print(f"{'='*50}")
    print(f"\n✅ Matched keywords: {result['match_rate']}")
    print(f"\n🎯 Top matched: {', '.join(result['matched_keywords'][:10])}")
    if result['missing_keywords']:
        print(f"\n⚠️ Missing keywords to add: {', '.join(result['missing_keywords'][:10])}")
    print(f"\nScore guide: 80+ = Strong match | 60-80 = Good | Below 60 = Needs work")