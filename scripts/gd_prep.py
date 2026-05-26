#!/usr/bin/env python3
"""
GD Prep Generator - Generate Group Discussion talking points
Usage: python gd_prep.py --topic "AI in Healthcare"
"""
import sys, argparse

GD_TOPICS = {
    "AI": {
        "pros": ["Increased efficiency", "24/7 availability", "Data-driven decisions", "Reduces human error"],
        "cons": ["Job displacement", "Privacy concerns", "Bias in algorithms", "High implementation cost"],
        "stats": ["AI market expected to reach $1.8T by 2030", "45% of companies have adopted AI"],
        "angle": "Focus on ethical AI implementation, not replacement"
    },
    "remote_work": {
        "pros": ["Work-life balance", "Access to global talent", "Cost savings", "Productivity increase"],
        "cons": ["Isolation", "Communication gaps", "Security risks", "Blurred work boundaries"],
        "stats": ["74% of companies plan to shift to hybrid", "Remote work saves companies $11K/employee/year"],
        "angle": "Hybrid model is the future, not fully remote"
    },
    "climate": {
        "pros": ["Renewable energy jobs", "Innovation drive", "Health benefits", "Energy independence"],
        "cons": ["High transition cost", "Developing countries impacted", "Job losses in fossil fuel", "Intermittency issues"],
        "stats": ["Global renewable capacity to double by 2027", "India targets 500GW by 2030"],
        "angle": "India's opportunity to lead in green technology"
    },
    "startup": {
        "pros": ["Innovation", "Job creation", "Economic growth", "Flexibility"],
        "cons": ["High failure rate", "Stress", "Funding challenges", "Work-life imbalance"],
        "stats": ["90% of startups fail", "Startups created 3M+ jobs in India"],
        "angle": "Government support and ecosystem growth are key"
    },
    "education": {
        "pros": ["Accessible learning", "Self-paced", "Lower cost", "Global resources"],
        "cons": ["Screen fatigue", "Lack of social interaction", "Digital divide", "Requires self-discipline"],
        "stats": ["EdTech market to reach $10.4B by 2025", "60M+ Indian students use digital learning"],
        "angle": "Blended learning is the optimal model"
    }
}

def generate(topic):
    data = GD_TOPICS.get(topic.lower(), {
        "pros": ["Innovation and progress", "Economic benefits", "Social development", "Competitive advantage"],
        "cons": ["Implementation challenges", "Cost implications", "Resistance to change", "Ethical concerns"],
        "stats": ["Industry growing at 15% CAGR", "Major economies investing heavily"],
        "angle": "Focus on balanced approach with stakeholder alignment"
    })
    
    print(f"\n{'='*60}")
    print(f"🎤 GROUP DISCUSSION: {topic}")
    print(f"{'='*60}")
    print(f"\n✅ PROS (For):")
    for i, p in enumerate(data["pros"], 1):
        print(f"  {i}. {p}")
    print(f"\n❌ CONS (Against):")
    for i, c in enumerate(data["cons"], 1):
        print(f"  {i}. {c}")
    print(f"\n📊 KEY STATS:")
    for s in data["stats"]:
        print(f"  • {s}")
    print(f"\n💡 SUGGESTED ANGLE:")
    print(f"  → {data['angle']}")
    print(f"\n🎯 OPENING TIP:")
    print(f"  Start with: \"I believe this topic has both opportunities and challenges. Let's explore...\"")
    print(f"{'='*60}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='GD Prep Generator')
    parser.add_argument('--topic', required=True, help='Topic for group discussion')
    args = parser.parse_args()
    generate(args.topic)