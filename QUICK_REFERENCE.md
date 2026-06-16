# FresherFlow Resume Parser - Quick Reference

## 🎯 One-Page Overview

```
INPUT: PDF Resume or Portfolio URL
  ↓
EXTRACT: Text, sections, contact info, skills
  ↓
PARSE: LLM enhancement with Claude
  ↓
STRUCTURE: Master CV JSON with validation
  ↓
OUTPUT: Structured data ready for job matching
```

---

## 📦 Files Overview

| File | Purpose | Size |
|------|---------|------|
| `master_cv.py` | Master CV schema (Pydantic models) | 400 LOC |
| `parser_tools.py` | PDF, contact, skill extractors | 380 LOC |
| `parser_agent.py` | LangGraph orchestrator | 360 LOC |
| `parser_api.py` | Flask REST API endpoints | 200 LOC |
| `resume_parser_ui.html` | Frontend UI component | 400 LOC |
| `test_parser.py` | Test suite (6 tests) | 300 LOC |

---

## 🚀 Quick Start (5 minutes)

### 1. Install & Setup
```bash
pip install -r requirements.txt
cp .env.example .env
# Add ANTHROPIC_API_KEY to .env
```

### 2. Test
```bash
python test_parser.py  # Should see: "6/6 passed"
```

### 3. Use
```python
from parser_agent import ParserAgent
parser = ParserAgent()
cv = parser.parse_workflow("resume.pdf")
print(cv.model_dump_json())
```

---

## 🔌 API Endpoints

### Parse PDF
```bash
POST /api/parser/parse-pdf
Content-Type: multipart/form-data

file: resume.pdf
user_input: {"name": "John", ...}  # optional
```

### Validate CV
```bash
POST /api/parser/validate-cv
Content-Type: application/json

{
  "cv": {...},
  "user_input": {"email": "new@email.com"}
}
```

### Health Check
```bash
GET /api/parser/health
```

---

## 🛠️ Key Classes

### MasterCV
```python
cv = MasterCV(
    name="John Doe",
    email="john@example.com",
    phone="+1234567890",
    location=Location(city="Bangalore", country="India"),
    skills=[Skill(name="Python", proficiency="expert")],
    experience=[Experience(role="Engineer", company="Corp", ...)],
    education=[Education(degree="B.Tech", university="IIT", ...)]
)

# Methods
cv.calculate_completion()       # 0-100%
cv.get_missing_fields()         # ["summary"]
cv.mark_null_fields()           # Update metadata
cv.to_json()                    # Export as dict
```

### ParserAgent
```python
parser = ParserAgent()

# Extract from PDF
cv = parser.extract_from_pdf("resume.pdf")

# Extract from portfolio
cv = parser.extract_from_portfolio("https://portfolio.com")

# Fill missing fields
cv = parser.fill_missing_fields(cv, {"name": "John"})

# Complete workflow
cv = parser.parse_workflow("resume.pdf", user_input={...})
```

---

## 🛠️ Extraction Tools

### PDFExtractor
```python
text = PDFExtractor.extract_text("resume.pdf")
sections = PDFExtractor.extract_sections(text)
# Returns: {section_name: section_text}
```

### ContactInfoExtractor
```python
email = ContactInfoExtractor.extract_email(text)
phone = ContactInfoExtractor.extract_phone(text)
name = ContactInfoExtractor.extract_name(text)
location = ContactInfoExtractor.extract_location(text)
```

### SkillExtractor
```python
skills = SkillExtractor.extract_skills(text)
# Returns: [Skill(name, proficiency, category), ...]
```

### SocialLinkExtractor
```python
links = SocialLinkExtractor.extract_social_links(text)
# Returns: SocialLinks(linkedin, github, portfolio)
```

---

## 📊 Master CV Schema

**Required:**
- `name: str`
- `email: str`
- `phone: str`
- `location: Location`

**Important:**
- `skills: List[Skill]`
- `experience: List[Experience]`
- `education: List[Education]`

**Optional:**
- `summary: str`
- `certifications: List[Cert]`
- `projects: List[Project]`
- `socialLinks: SocialLinks`
- `languages: List[Language]`

**Metadata:**
- `source: str` - "pdf" | "portfolio" | "manual"
- `completionPercentage: int` - 0-100
- `nullFields: List[str]` - Missing required fields

---

## 🧪 Testing

```bash
# Run all tests
python test_parser.py

# Expected output:
# ✓ Basic Text Extraction: PASS
# ✓ Skill Extraction: PASS
# ✓ Contact Extraction: PASS
# ✓ Master CV Schema: PASS
# ✓ LLM Parsing: PASS
# ✓ Field Validation: PASS
# Total: 6/6 passed
```

---

## 🔧 Configuration

### Environment Variables
```bash
# Required
ANTHROPIC_API_KEY=sk-ant-...

# Optional
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
FLASK_ENV=development
DEBUG=true
```

### Modify Skill Dictionary
```python
from parser_tools import SkillExtractor

# Add new skill
SkillExtractor.SKILL_KEYWORDS["technical"].append("rust")

# Add soft skill
SkillExtractor.SKILL_KEYWORDS["soft"].append("negotiation")
```

---

## 🐛 Common Issues

| Issue | Solution |
|-------|----------|
| PDF text not extracted | Check PDF is readable (not scanned/encrypted) |
| LLM returns error | Verify ANTHROPIC_API_KEY in .env |
| Skills not detected | Check exact skill name in SKILL_KEYWORDS |
| Email not found | Verify email format in resume (name@domain.com) |
| Location not detected | Add city/country manually in form |

---

## 📈 What's Next

### Phase 2: Matcher Agent
- Search jobs matching Master CV
- Calculate ATS scores
- Rank jobs by relevance

### Phase 3: Tailor Agent  
- Customize CV for job
- Generate LaTeX resume
- Check ATS score (≥95)

### Phase 4: Apply Flow
- Show matched jobs
- Download tailored CV
- Redirect to application

---

## 💡 Usage Examples

### Example 1: Parse & View
```python
from parser_agent import ParserAgent
import json

parser = ParserAgent()
cv = parser.parse_workflow("john_resume.pdf")

print(json.dumps(cv.to_json(), indent=2))
```

### Example 2: Parse + Fill Missing
```python
parser = ParserAgent()
cv = parser.extract_from_pdf("resume.pdf")

user_data = {
    "name": "Jane Smith",
    "email": "jane@company.com",
    "phone": "+1234567890"
}

cv = parser.fill_missing_fields(cv, user_data)
print(f"Completion: {cv.calculate_completion()}%")
```

### Example 3: API Call
```python
import requests

files = {'file': open('resume.pdf', 'rb')}
response = requests.post('http://localhost:8080/api/parser/parse-pdf', 
                        files=files)
result = response.json()

print(f"Status: {result['status']}")
print(f"Completion: {result['completion']}%")
print(f"Missing: {result['missing_fields']}")
```

---

## 📚 Documentation

- **Complete Guide:** `PARSER_PHASE1_README.md`
- **System Architecture:** `RESUME_WORKFLOW_PLAN.md`
- **Implementation Details:** `IMPLEMENTATION_SUMMARY.md`
- **Code Comments:** See docstrings in source files

---

## 🎯 Performance

| Operation | Time |
|-----------|------|
| PDF text extraction | 0.5 - 2 seconds |
| LLM parsing | 2 - 5 seconds |
| Complete workflow | 3 - 8 seconds |
| Validation | < 0.1 seconds |

---

## ✅ Checklist

Before moving to Phase 2:

- [ ] All tests passing (`test_parser.py`)
- [ ] API endpoints working
- [ ] UI component displays correctly
- [ ] Sample resume processed successfully
- [ ] Master CV saved and retrievable
- [ ] Missing fields identified correctly
- [ ] LLM parsing enhancing extraction
- [ ] Error handling working
- [ ] Documentation reviewed
- [ ] Ready for job matching phase

---

## 🔗 Quick Links

- GitHub Issues: Report parsing failures
- Documentation: `PARSER_PHASE1_README.md`
- Tests: `test_parser.py`
- Examples: See docstrings in `parser_agent.py`

---

**Version:** 1.0  
**Status:** ✅ Production Ready  
**Last Updated:** June 16, 2024
