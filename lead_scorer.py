from typing import Dict

def score_lead(lead_data: Dict) -> Dict:
    """
    Score a lead based on qualification criteria.
    Returns a dict with score (0-100) and category (hot/warm/cold).
    """
    score = 0
    reasoning = []
    
    # Budget scoring (0-30 points)
    budget_max = lead_data.get('budget_max', 0)
    if budget_max >= 1000000:
        score += 30
        reasoning.append("High budget (>$1M): +30")
    elif budget_max >= 500000:
        score += 20
        reasoning.append("Good budget ($500K-$1M): +20")
    elif budget_max >= 250000:
        score += 10
        reasoning.append("Moderate budget ($250K-$500K): +10")
    else:
        score += 5
        reasoning.append("Lower budget (<$250K): +5")
    
    # Timeline scoring (0-30 points)
    timeline = lead_data.get('timeline', '').lower()
    if 'urgent' in timeline or 'immediately' in timeline or 'asap' in timeline:
        score += 30
        reasoning.append("Urgent timeline: +30")
    elif '1-3 month' in timeline or 'soon' in timeline:
        score += 20
        reasoning.append("Near-term timeline (1-3 months): +20")
    elif '3-6 month' in timeline:
        score += 10
        reasoning.append("Medium timeline (3-6 months): +10")
    else:
        score += 5
        reasoning.append("Long timeline or browsing: +5")
    
    # Location specificity (0-15 points)
    location = lead_data.get('location', '')
    if location and len(location) > 3:
        score += 15
        reasoning.append("Specific location preference: +15")
    else:
        score += 5
        reasoning.append("Vague location: +5")
    
    # Property type specificity (0-10 points)
    property_type = lead_data.get('property_type', '')
    if property_type and property_type.lower() not in ['any', 'not sure']:
        score += 10
        reasoning.append("Clear property type preference: +10")
    else:
        score += 3
        reasoning.append("Unclear property type: +3")
    
    # Situation assessment (0-15 points)
    situation = lead_data.get('situation', '').lower()
    if 'cash buyer' in situation or 'pre-approved' in situation:
        score += 15
        reasoning.append("Financially ready (cash/pre-approved): +15")
    elif 'first-time' in situation or 'selling current' in situation:
        score += 10
        reasoning.append("Motivated buyer situation: +10")
    elif 'investor' in situation:
        score += 12
        reasoning.append("Investor (likely experienced): +12")
    else:
        score += 5
        reasoning.append("Standard situation: +5")
    
    # Determine category
    if score >= 80:
        category = "hot"
    elif score >= 50:
        category = "warm"
    else:
        category = "cold"
    
    return {
        "score": score,
        "category": category,
        "reasoning": reasoning
    }
