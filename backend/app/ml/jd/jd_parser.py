import re
from app.models.ml_schemas import JobDescriptionParseResult
from app.ml.skills.extraction import skill_extractor
from typing import List

class JDParser:
    def parse(self, text: str) -> JobDescriptionParseResult:
        """
        Parses raw job description text to extract skills, experience, etc.
        """
        # Extract skills using the SkillExtractor
        extracted_skills, _ = skill_extractor.extract(text)
        
        # Simple heuristic to split into required vs preferred based on position in text
        # For Phase 2, we do a basic split. In production, use ML sequence classification.
        req_skills = []
        pref_skills = []
        
        pref_keywords = ["preferred", "plus", "nice to have", "bonus"]
        
        lines = text.lower().split('\n')
        in_preferred_section = False
        
        # Extract Experience Years using Regex
        exp_matches = re.findall(r'(\d+)(?:\s*-\s*\d+)?\+?\s*(?:years?|yrs?)(?:\s*of)?\s*(?:experience|exp)', text.lower())
        years = 0.0
        if exp_matches:
            # Take the highest number found
            years = float(max([int(m) for m in exp_matches]))

        # Split skills based on whether they appear in a "preferred" context
        for skill in extracted_skills:
            # Check context around the skill
            idx = text.lower().find(skill.lower())
            if idx != -1:
                context = text.lower()[max(0, idx-50):min(len(text), idx+50)]
                if any(k in context for k in pref_keywords):
                    pref_skills.append(skill)
                else:
                    req_skills.append(skill)
            else:
                req_skills.append(skill)

        # Extract Keywords (Nouns/Proper Nouns) - using spacy via skill extractor nlp
        keywords = []
        if skill_extractor.nlp:
            doc = skill_extractor.nlp(text)
            keywords = list(set([ent.text for ent in doc.ents if ent.label_ in ['ORG', 'PRODUCT', 'GPE']]))

        return JobDescriptionParseResult(
            required_skills=req_skills,
            preferred_skills=pref_skills,
            experience_years=years,
            education=[], # Placeholder for education extraction
            keywords=keywords
        )

jd_parser = JDParser()
