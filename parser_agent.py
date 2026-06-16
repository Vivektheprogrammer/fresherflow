"""
Parser Agent using LangGraph - Main orchestrator for resume parsing
Workflow: PDF/URL → Extract text → Parse with LLM → Structured JSON → Master CV
"""

import json
import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from master_cv import MasterCV, Location, Skill, Experience, Education
from parser_tools import ResumeParserUnstructured, PDFExtractor, ContactInfoExtractor, SkillExtractor

load_dotenv()


class ParserAgent:
    """
    LangGraph Parser Agent for structured resume extraction
    Uses Claude for intelligent parsing and schema compliance
    """
    
    def __init__(self):
        """Initialize with Claude LLM"""
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.llm = None
        self.parser = ResumeParserUnstructured()
    
    def extract_from_pdf(self, pdf_path: str) -> MasterCV:
        """
        Step 1: Extract resume data from PDF
        Returns: Structured Master CV with null fields marked
        """
        print(f"[Parser] Extracting text from PDF: {pdf_path}")
        
        # Use basic extractor first
        basic_cv = self.parser.parse_pdf(pdf_path)
        
        # Get raw text for LLM enhancement
        text = PDFExtractor.extract_text(pdf_path)
        
        # Enhance with LLM parsing
        enhanced_cv = self._enhance_with_llm(text, basic_cv)
        
        return enhanced_cv
    
    def extract_from_portfolio(self, portfolio_url: str) -> MasterCV:
        """
        Step 2: Extract resume data from portfolio URL using web scraping
        Returns: Structured Master CV with null fields marked
        
        Note: Requires Selenium/BeautifulSoup setup
        """
        print(f"[Parser] Extracting from portfolio: {portfolio_url}")
        
        # This would use Selenium to scrape the portfolio
        # For MVP, return empty CV with null fields
        cv = MasterCV(
            name="",
            email="",
            phone="",
            location=Location(city="", country=""),
            metadata={"source": "portfolio"}
        )
        cv.mark_null_fields()
        return cv
    
    def _enhance_with_llm(self, resume_text: str, basic_cv: MasterCV) -> MasterCV:
        """
        Use Claude to parse resume text and extract structured data
        Ensures compliance with Master CV schema
        """
        print("[Parser] Enhancing extraction with LLM...")
        
        extraction_prompt = f"""
You are a resume parser. Extract all resume information and return ONLY valid JSON matching this schema:

{{
  "name": "string",
  "email": "string",
  "phone": "string",
  "location": {{"city": "string", "country": "string"}},
  "summary": "string or null",
  "skills": [
    {{"name": "string", "proficiency": "beginner|intermediate|expert", "category": "technical|soft|domain"}}
  ],
  "experience": [
    {{
      "role": "string",
      "company": "string",
      "startDate": "YYYY-MM",
      "endDate": "YYYY-MM or 'present'",
      "description": "string",
      "responsibilities": ["string"]
    }}
  ],
  "education": [
    {{
      "degree": "string",
      "university": "string",
      "field": "string or null",
      "graduationYear": "YYYY",
      "gpa": "float or null"
    }}
  ],
  "certifications": [
    {{"name": "string", "issuer": "string", "issueDate": "YYYY", "expiryDate": "YYYY or null"}}
  ],
  "projects": [
    {{"title": "string", "description": "string", "technologies": ["string"], "repositoryUrl": "URL or null", "date": "YYYY-MM"}}
  ],
  "socialLinks": {{
    "linkedin": "URL or null",
    "github": "URL or null",
    "portfolio": "URL or null"
  }},
  "languages": [
    {{"name": "string", "proficiency": "beginner|intermediate|fluent|native"}}
  ]
}}

Resume text:
{resume_text}

Return ONLY the JSON object, no other text.
"""
        
        try:
            if not self.llm:
                if not self.api_key:
                    print("[Parser] Warning: ANTHROPIC_API_KEY not found in environment. Skipping LLM enhancement.")
                    return basic_cv
                self.llm = ChatAnthropic(
                    model="claude-3-5-sonnet-20241022",  # Use Claude Sonnet
                    temperature=0.1,  # Low temp for structured output
                    api_key=self.api_key
                )
            # Call Claude
            response = self.llm.invoke([
                SystemMessage(content="You are an expert resume parser. Extract all information and return valid JSON."),
                HumanMessage(content=extraction_prompt)
            ])
            
            # Parse response
            response_text = response.content.strip()
            
            # Try to extract JSON from response
            try:
                data = json.loads(response_text)
            except json.JSONDecodeError:
                # Try to find JSON in response
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group())
                else:
                    print("[Parser] Warning: Could not parse LLM response, using basic extraction")
                    return basic_cv
            
            # Reconstruct Master CV from parsed data
            cv = self._reconstruct_cv(data)
            return cv
            
        except Exception as e:
            print(f"[Parser] LLM enhancement failed: {e}, using basic extraction")
            return basic_cv
    
    def _reconstruct_cv(self, parsed_data: Dict[str, Any]) -> MasterCV:
        """Reconstruct Master CV from parsed data"""
        
        # Extract skills
        skills = []
        for skill_data in parsed_data.get("skills", []):
            try:
                skills.append(Skill(**skill_data))
            except:
                pass
        
        # Extract experience
        experiences = []
        for exp_data in parsed_data.get("experience", []):
            try:
                experiences.append(Experience(**exp_data))
            except:
                pass
        
        # Extract education
        education = []
        for edu_data in parsed_data.get("education", []):
            try:
                education.append(Education(**edu_data))
            except:
                pass
        
        # Create CV
        cv = MasterCV(
            name=parsed_data.get("name", ""),
            email=parsed_data.get("email", ""),
            phone=parsed_data.get("phone", ""),
            location=Location(**parsed_data.get("location", {"city": "", "country": ""})),
            summary=parsed_data.get("summary"),
            skills=skills,
            experience=experiences,
            education=education,
            metadata={"source": "pdf"}
        )
        
        cv.mark_null_fields()
        cv.calculate_completion()
        return cv
    
    def fill_missing_fields(self, cv: MasterCV, user_input: Dict[str, Any]) -> MasterCV:
        """
        Step 3: Fill missing required fields from user input
        Input format: {"name": "John", "email": "john@example.com", ...}
        """
        print("[Parser] Filling missing fields from user input...")
        
        if user_input.get("name"):
            cv.name = user_input["name"]
        if user_input.get("email"):
            cv.email = user_input["email"]
        if user_input.get("phone"):
            cv.phone = user_input["phone"]
        if user_input.get("location"):
            loc_data = user_input["location"]
            cv.location = Location(
                city=loc_data.get("city", cv.location.city),
                country=loc_data.get("country", cv.location.country)
            )
        
        # Recalculate completion and null fields
        cv.mark_null_fields()
        cv.calculate_completion()
        
        return cv
    
    def parse_workflow(self, pdf_path: str, user_input: Optional[Dict[str, Any]] = None) -> MasterCV:
        """
        Complete parsing workflow:
        1. Extract from PDF
        2. Fill missing fields
        3. Return structured Master CV
        """
        print("[Parser Agent] Starting parse workflow...")
        
        # Step 1: Extract from PDF
        cv = self.extract_from_pdf(pdf_path)
        print(f"[Parser] Extraction complete. Completion: {cv.metadata.completionPercentage}%")
        print(f"[Parser] Missing fields: {cv.metadata.nullFields}")
        
        # Step 2: Fill missing fields if provided
        if user_input:
            cv = self.fill_missing_fields(cv, user_input)
            print(f"[Parser] Fields updated. New completion: {cv.metadata.completionPercentage}%")
        
        return cv


# Example usage
if __name__ == "__main__":
    parser_agent = ParserAgent()
    
    # Example: Parse a PDF
    # cv = parser_agent.parse_workflow("sample_resume.pdf")
    # print("\nExtracted Master CV:")
    # print(cv.model_dump_json(indent=2))
    
    # Example: Parse PDF + fill missing fields
    # user_input = {
    #     "name": "John Doe",
    #     "email": "john@example.com",
    #     "phone": "+1234567890",
    #     "location": {"city": "Bangalore", "country": "India"}
    # }
    # cv = parser_agent.parse_workflow("sample_resume.pdf", user_input)
