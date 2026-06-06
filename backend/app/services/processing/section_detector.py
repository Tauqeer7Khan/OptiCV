import re
from typing import Dict, Any, List
from app.core.logging import logger

class SectionDetector:
    def __init__(self):
        # Common resume section headers
        self.section_patterns = {
            "summary": r"^(?:summary|profile|professional summary|objective|about me)$",
            "experience": r"^(?:experience|work experience|professional experience|employment history|work history)$",
            "education": r"^(?:education|academic background|academic qualifications)$",
            "skills": r"^(?:skills|technical skills|core competencies|expertise)$",
            "projects": r"^(?:projects|personal projects|academic projects)$",
            "certifications": r"^(?:certifications|licenses|courses)$",
            "languages": r"^(?:languages|language skills)$",
            "achievements": r"^(?:achievements|awards|honors)$",
            "interests": r"^(?:interests|hobbies)$"
        }
        
    def _is_header(self, line: str) -> str | None:
        """Checks if a line matches any section header pattern."""
        # A header is usually short (e.g., < 50 chars)
        if len(line) > 50:
            return None
            
        clean_line = line.strip().lower()
        # Remove non-alphanumeric characters for matching
        clean_line = re.sub(r'[^a-z0-9\s]', '', clean_line).strip()
        
        for section, pattern in self.section_patterns.items():
            if re.match(pattern, clean_line):
                return section
        return None

    def detect_sections(self, text: str) -> Dict[str, Any]:
        """
        Splits resume text into sections based on headers.
        """
        sections = {
            "contact": {},
            "summary": "",
            "skills": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "languages": [],
            "unclassified": []
        }
        
        lines = text.split('\n')
        current_section = "unclassified"
        current_content = []
        
        # Simple Contact info extraction
        # Assumes contact info is typically at the top before any major header
        contact_extracted = False

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
                
            detected_header = self._is_header(line_str)
            
            if detected_header:
                # Save previous section content
                if current_content:
                    self._save_section_content(sections, current_section, current_content)
                current_section = detected_header
                current_content = []
                contact_extracted = True # Past contact info zone
            else:
                if not contact_extracted and current_section == "unclassified":
                    self._extract_contact_info(line_str, sections["contact"])
                current_content.append(line_str)
                
        # Save last section
        if current_content:
            self._save_section_content(sections, current_section, current_content)
            
        return sections

    def _save_section_content(self, sections: Dict[str, Any], section_name: str, content: List[str]):
        text_block = "\n".join(content)
        if section_name in ["summary", "unclassified"]:
            sections[section_name] += ("\n" + text_block if sections[section_name] else text_block)
        else:
            # For lists like skills, experience, just append as a block for now
            # In a more advanced version, this would parse individual items
            sections[section_name].append(text_block)

    def _extract_contact_info(self, line: str, contact_dict: Dict[str, str]):
        """Basic regex-based contact info extraction."""
        # Email
        if "email" not in contact_dict:
            email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', line)
            if email_match:
                contact_dict["email"] = email_match.group(0)
                
        # Phone
        if "phone" not in contact_dict:
            phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', line)
            if phone_match:
                contact_dict["phone"] = phone_match.group(0)
                
        # LinkedIn
        if "linkedin" not in contact_dict:
            linkedin_match = re.search(r'(?:linkedin\.com\/in\/[\w\-]+)', line, re.IGNORECASE)
            if linkedin_match:
                contact_dict["linkedin"] = linkedin_match.group(0)

        # Name heuristic: if it's the first few lines and no other info, might be name
        if "name" not in contact_dict and len(line) < 40 and not re.search(r'\d', line):
            # This is a very rough heuristic for Phase 1
            contact_dict["name"] = line

section_detector = SectionDetector()
