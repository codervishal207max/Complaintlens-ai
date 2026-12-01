"""Hindi / English / Hinglish handling.

Deterministic concept normalization: maps multilingual cue words to canonical concept
tokens. Used (a) to help the TF-IDF fallback relate Hindi/Hinglish/English text and
(b) as transparent evidence for root-cause rules. Sentence-Transformers handles the
semantic part when available; concepts remain the explainable layer.
"""
import re

CONCEPTS: dict[str, str] = {
    "water": r"water|paani|pani|पानी|\bnal\b|नल|\btap\b|jal\b|जल",
    "leak": r"leak|लीक|लीकेज|leakage|फट[ाी]|broken pipe|pipe.*(fat|tuta|broken)",
    "pressure": r"pressure|प्रेशर|दबाव",
    "no_supply": r"no (tap )?water|not coming|nahi aa|नहीं आ|सप्लाई बंद|supply (is )?band|no supply",
    "irregular_timing": r"timing|irregular|fix nahi",
    "streetlight": r"street ?light|स्ट्रीट लाइट|lights? (is |are )?(off|band)",
    "bulb_fuse": r"bulb|fuse|फ्यूज|बल्ब",
    "pothole": r"pothole|gadd|गड्ढ|road.*(damage|broken)|sadak|सड़क",
    "repair_failed": r"again|dobara|दोबारा|patch came off|after cleaning|safai ke baad|baar baar|बार[- ]?बार|repeatedly|keep",
    "garbage": r"garbage|kachra|kuda|कचरा|waste|dustbin",
    "missed_collection": r"not collected|nahi (aa|utha)|नहीं (आती|उठाया)|does not come|missed|piling|jama|जमा",
    "drain": r"drain|sewer|sewage|nali|नाली|सीवर|ganda paani|गंदा पानी",
    "blocked": r"block|choke|jam\b|जाम|overflow",
    "electricity": r"electric|power cut|bijli|बिजली|voltage|वोल्टेज|transformer|ट्रांसफार्मर",
    "power_cut": r"power cut|bijli.*jaati|बिजली कट|no electricity|outage",
    "transformer": r"transformer|ट्रांसफार्मर|trip",
    "voltage": r"voltage|वोल्टेज",
    "document": r"certificate|document|application|प्रमाण|आवेदन|verification",
    "pending": r"pending|lambit|लंबित|stuck|delay|deri|not issued|जारी नहीं|no update|update nahi",
}
_COMPILED = {k: re.compile(v, re.I) for k, v in CONCEPTS.items()}


def detect_language(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi"
    hing = re.search(r"\b(nahi|hai|hain|me|ka|ki|ko|baar|paani|bijli|kachra|raha|rahi|nali|sadak)\b", text, re.I)
    return "Hinglish" if hing else "English"


def extract_concepts(text: str) -> set[str]:
    return {k for k, rx in _COMPILED.items() if rx.search(text or "")}


def normalize_for_embedding(text: str) -> str:
    """Original text + canonical concept tokens (helps lexical fallback across languages)."""
    concepts = sorted(extract_concepts(text))
    return f"{text} " + " ".join(f"cpt{c.replace('_', '')}" for c in concepts * 2)
