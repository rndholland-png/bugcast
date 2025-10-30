
from typing import Dict, List
import json, re

def hashtagify(city: str) -> str:
    return "#" + re.sub(r"[, ]+", "", city)

def gbp_post(city: str, pest: str, score: int, start_date: str) -> str:
    city_tag = hashtagify(city)
    return (
        f"{city} {pest.title()} Alert ({start_date}):\n"
        f"Weather is driving {pest} activity. Book a same-day inspection—licensed techs, kid- and pet-safe treatments. "
        f"Call now or schedule online.\n"
        f"{city_tag} #pestcontrol #{pest} #localbusiness"
    )

def faq_block(city: str, pest: str) -> List[Dict[str, str]]:
    return [
        {"question": f"Why are {pest} increasing in {city} this week?",
         "answer": f"Recent weather patterns create ideal conditions for {pest}. Our local team can inspect and treat the same day in most cases."},
        {"question": f"How fast can you treat {pest} in {city}?",
         "answer": "Often within 24 hours. We offer targeted treatments and preventative barriers."},
    ]

def schema_faq(city: str, pest: str, faqs: List[Dict[str,str]]) -> str:
    items = [{"@type":"Question","name":f["question"],"acceptedAnswer":{"@type":"Answer","text":f["answer"]}} for f in faqs]
    data = {"@context":"https://schema.org","@type":"FAQPage","mainEntity": items}
    return json.dumps(data, ensure_ascii=False, indent=2)

def schema_service(city: str, pest: str, phone: str = None) -> str:
    data = {"@context":"https://schema.org","@type":"Service",
            "name": f"{pest.title()} Control - {city}",
            "areaServed": city,
            "serviceType": f"{pest.title()} Control"}
    if phone:
        data["provider"] = {"@type":"LocalBusiness","telephone": phone}
    return json.dumps(data, ensure_ascii=False, indent=2)
