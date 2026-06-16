# Getting Started with FresherFlow Resume Parser

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment
```bash
cp .env.example .env
# Edit .env and add your API keys
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

### Step 3: Test the System
```bash
python test_parser.py
```

Expected output:
```
✓ Basic Text Extraction: PASS
✓ Skill Extraction: PASS
✓ Contact Extraction: PASS
✓ Master CV Schema: PASS
✓ LLM Parsing: PASS
✓ Field Validation: PASS

Total: 6/6 passed
```

---

## 📖 Documentation Guide

Read these in order based on your needs:

### 5-Minute Overview
**File:** `QUICK_REFERENCE.md`
- One-page summary
- API endpoints
- Common code examples
- Troubleshooting

### 15-Minute Implementation Guide
**File:** `PARSER_PHASE1_README.md`
- Complete setup instructions
- Feature overview
- Code examples
- Testing guide
- Configuration

### 20-Minute Architecture Deep Dive
**File:** `ARCHITECTURE_DIAGRAM.md`
- System architecture
- Data flow diagrams
- Phase transitions
- Scalability path

### 30-Minute Complete Reference
**File:** `IMPLEMENTATION_SUMMARY.md`
- Full technical breakdown
- All features listed
- Tech stack details
- Future enhancements

### Project Overview
**File:** `PROJECT_COMPLETION_REPORT.md`
- What was built
- Quality metrics
- Success criteria
- Next steps

---

## 💻 Usage Examples

### Example 1: Basic Resume Parsing

```python
from parser_agent import ParserAgent

# Create parser
parser = ParserAgent()

# Parse resume
cv = parser.parse_workflow("john_resume.pdf")

# View extracted data
print(f"Name: {cv.name}")
print(f"Email: {cv.email}")
print(f"Phone: {cv.phone}")
print(f"Skills: {[s.name for s in cv.skills]}")
print(f"Completion: {cv.metadata.completionPercentage}%")

# Export as JSON
import json
print(json.dumps(cv.to_json(), indent=2))
```

### Example 2: Parse + Fill Missing Fields

```python
from parser_agent import ParserAgent

parser = ParserAgent()

# Step 1: Extract from PDF
cv = parser.extract_from_pdf("resume.pdf")

# Step 2: Check what's missing
missing = cv.get_missing_fields()
print(f"Missing fields: {missing}")

# Step 3: Fill missing data
user_input = {
    "name": "Jane Doe",
    "email": "jane@company.com",
    "phone": "+1234567890",
    "location": {"city": "San Francisco", "country": "USA"}
}
cv = parser.fill_missing_fields(cv, user_input)

# Step 4: Verify completion
completion = cv.calculate_completion()
print(f"Completion: {completion}%")

# Step 5: Check if all required fields are filled
missing_after = cv.get_missing_fields()
print(f"Still missing: {missing_after if missing_after else 'Nothing!'}")
```

### Example 3: Using the REST API

```bash
# Parse a resume file
curl -X POST http://localhost:8080/api/parser/parse-pdf \
  -F "file=@resume.pdf" \
  -H "Content-Type: multipart/form-data"

# Response:
# {
#   "status": "success",
#   "data": {...Master CV JSON...},
#   "missing_fields": ["summary", "projects"],
#   "completion": 85
# }
```

### Example 4: Advanced - Skill Extraction

```python
from parser_tools import SkillExtractor

# Extract skills from any text
resume_text = """
Senior Python Engineer with expertise in Django and PostgreSQL.
Experience with Docker, Kubernetes, AWS, and Terraform.
Strong communication and leadership skills.
"""

skills = SkillExtractor.extract_skills(resume_text)

print("Detected skills:")
for skill in skills:
    print(f"  • {skill.name} ({skill.proficiency}) [{skill.category}]")

# Add custom skill
SkillExtractor.SKILL_KEYWORDS["technical"].append("rust")

# Re-extract
resume_with_rust = resume_text + " Familiar with Rust."
skills_v2 = SkillExtractor.extract_skills(resume_with_rust)
```

---

## 🔌 API Integration

### Integrate into Existing Flask App

```python
# In your app.py
from flask import Flask
from parser_api import parser_bp

app = Flask(__name__)

# Register parser blueprint
app.register_blueprint(parser_bp)

# Now you have:
# - POST /api/parser/parse-pdf
# - POST /api/parser/validate-cv
# - GET /api/parser/health

if __name__ == '__main__':
    app.run(debug=True)
```

### Call from Frontend JavaScript

```javascript
// Upload and parse resume
async function parseResume(file) {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch('/api/parser/parse-pdf', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  
  if (result.status === 'success') {
    console.log('Master CV:', result.data);
    console.log('Completion:', result.completion + '%');
    console.log('Missing fields:', result.missing_fields);
  } else {
    console.error('Parse error:', result.message);
  }
}
```

---

## 📊 Master CV Schema Reference

### Required Fields
```json
{
  "name": "string",
  "email": "string@example.com",
  "phone": "+1234567890",
  "location": {
    "city": "San Francisco",
    "country": "USA"
  }
}
```

### Optional but Common
```json
{
  "summary": "Professional summary...",
  "skills": [
    {
      "name": "Python",
      "proficiency": "expert",
      "category": "technical"
    }
  ],
  "experience": [
    {
      "role": "Senior Engineer",
      "company": "Tech Corp",
      "startDate": "2021-01",
      "endDate": "present",
      "description": "Led backend team...",
      "responsibilities": ["Task 1", "Task 2"]
    }
  ],
  "education": [
    {
      "degree": "B.Tech",
      "university": "IIT",
      "field": "Computer Science",
      "graduationYear": 2019,
      "gpa": 3.8
    }
  ]
}
```

### Full Schema with Metadata
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "location": {...},
  "summary": "...",
  "skills": [...],
  "experience": [...],
  "education": [...],
  "certifications": [...],
  "projects": [...],
  "socialLinks": {...},
  "languages": [...],
  "metadata": {
    "source": "pdf",
    "createdAt": "2024-06-16T19:13:00Z",
    "updatedAt": "2024-06-16T19:13:00Z",
    "completionPercentage": 92,
    "nullFields": ["certifications", "projects"]
  }
}
```

---

## 🛠️ Customization

### Add New Skills

```python
from parser_tools import SkillExtractor

# Add to technical skills
SkillExtractor.SKILL_KEYWORDS["technical"].extend([
    "webgl",
    "threejs",
    "babylon.js",
    "rust",
    "golang"
])

# Add to soft skills
SkillExtractor.SKILL_KEYWORDS["soft"].extend([
    "mentorship",
    "negotiation",
    "public speaking"
])
```

### Modify Location Detection

```python
from parser_tools import ContactInfoExtractor

# Add new cities
india_cities = ["bangalore", "pune", "goa", "bhopal"]
text = "I'm based in Bhopal"
location = ContactInfoExtractor.extract_location(text)
```

### Change LLM Provider

```python
from langchain_openai import ChatOpenAI
import os

# In parser_agent.py, replace:
# self.llm = ChatAnthropic(...)
# With:
self.llm = ChatOpenAI(
    model="gpt-4",
    api_key=os.getenv("OPENAI_API_KEY")
)
```

---

## 🧪 Testing Your Setup

### Run Individual Tests

```bash
# Test text extraction
python -c "from test_parser import test_basic_extraction; test_basic_extraction()"

# Test skill extraction
python -c "from test_parser import test_skill_extraction; test_skill_extraction()"

# Test contact extraction
python -c "from test_parser import test_contact_extraction; test_contact_extraction()"

# Test schema validation
python -c "from test_parser import test_master_cv_schema; test_master_cv_schema()"
```

### Debug Resume Parsing

```python
from parser_agent import ParserAgent
from parser_tools import PDFExtractor

# Step 1: Extract text
text = PDFExtractor.extract_text("resume.pdf")
print(f"Extracted {len(text)} characters")

# Step 2: Identify sections
sections = PDFExtractor.extract_sections(text)
print(f"Found sections: {list(sections.keys())}")

# Step 3: Extract contact info
from parser_tools import ContactInfoExtractor
email = ContactInfoExtractor.extract_email(text)
phone = ContactInfoExtractor.extract_phone(text)
print(f"Email: {email}, Phone: {phone}")

# Step 4: Extract skills
from parser_tools import SkillExtractor
skills = SkillExtractor.extract_skills(text)
print(f"Found {len(skills)} skills")

# Step 5: Full parse with LLM
parser = ParserAgent()
cv = parser.parse_workflow("resume.pdf")
print(cv.to_json())
```

---

## 🚨 Common Issues & Solutions

### Issue: "ANTHROPIC_API_KEY not found"
**Solution:**
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key"
# Verify:
python -c "import os; print(os.getenv('ANTHROPIC_API_KEY'))"
```

### Issue: PDF text not extracting
**Solution:**
- Check if PDF is readable (not scanned/image-based)
- Try converting PDF to text first
- Install pdfplumber: `pip install pdfplumber`

### Issue: Skills not being detected
**Solution:**
- Check skill name is in SKILL_KEYWORDS dictionary
- Skill matching is case-insensitive
- Add custom skills if needed
- Check resume text contains exact skill name

### Issue: LLM returns empty or invalid JSON
**Solution:**
- Check API key is valid
- Verify API rate limits
- Try with simpler resume
- Check internet connection
- System will fall back to basic extraction

---

## 📈 Next Steps

### Now that Parser is Ready:

1. **Test with Real Resume**
   ```bash
   python -c "from parser_agent import ParserAgent; cv = ParserAgent().parse_workflow('your_resume.pdf'); print(cv.to_json())"
   ```

2. **Integrate API into Main App**
   - Add `parser_bp` to Flask app
   - Test REST endpoints

3. **Build Phase 2: Matcher Agent**
   - Search jobs using Master CV
   - Calculate ATS scores
   - Rank by relevance

4. **Add Frontend Integration**
   - Embed `resume_parser_ui.html` in main app
   - Connect to `/api/parser/parse-pdf` endpoint

---

## 📚 Further Reading

1. **For Developers:** `PARSER_PHASE1_README.md`
2. **For Architects:** `ARCHITECTURE_DIAGRAM.md`
3. **For Quick Reference:** `QUICK_REFERENCE.md`
4. **For Full Details:** `IMPLEMENTATION_SUMMARY.md`

---

## ✅ Verification

Everything is working if:

```bash
$ python test_parser.py
==============================================================
  FresherFlow Parser Agent - Test Suite
==============================================================

✓ Basic Text Extraction: PASS
✓ Skill Extraction: PASS
✓ Contact Extraction: PASS
✓ Master CV Schema: PASS
✓ LLM Parsing: PASS
✓ Field Validation: PASS

Total: 6/6 passed
```

---

## 🎉 You're Ready!

The Parser Agent is production-ready. Start using it in Phase 2 to build the Matcher Agent for job searching and CV matching.

**Happy parsing! 🚀**

---

**Version:** 1.0  
**Updated:** June 16, 2024
