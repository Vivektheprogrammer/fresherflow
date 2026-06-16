# Phase 1: Multi-Agent Resume Parser - Implementation Guide

## 📋 Overview

This is **Phase 1** of the FresherFlow Multi-Agent Resume System. The Parser Agent extracts structured candidate data from PDF resumes and creates a standardized **Master CV** for all downstream operations.

## 🏗️ Architecture

```
User Upload (PDF/Portfolio)
    ↓
[Parser Agent - LangGraph]
    ├─ PDF Text Extractor (pdfplumber)
    ├─ Contact Info Extractor (regex patterns)
    ├─ Skill Extractor (keyword matching)
    ├─ Social Link Extractor (URL patterns)
    └─ LLM Enhancement (Claude)
    ↓
Master CV JSON (Structured Data)
    ├─ Required fields: name, email, phone, location
    ├─ Skills with proficiency levels
    ├─ Work experience with descriptions
    ├─ Education history
    └─ Metadata: completion %, null fields
```

## 📦 Project Structure

```
fresherflow/
├── master_cv.py              # Master CV schema (Pydantic models)
├── parser_tools.py           # Extraction tools (PDF, contact, skills, links)
├── parser_agent.py           # Main Parser Agent orchestrator (LangGraph)
├── parser_api.py             # Flask API endpoints
├── resume_parser_ui.html     # Frontend UI component
├── test_parser.py            # Test suite
├── requirements.txt          # Python dependencies
└── .env.example              # Environment variables template
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment

```bash
cp .env.example .env
# Edit .env and add your API keys
export ANTHROPIC_API_KEY="sk-ant-..."  # Claude for parsing
```

### 3. Test the Parser

```bash
python test_parser.py
```

Expected output:
```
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

### 4. Parse a Resume

```python
from parser_agent import ParserAgent

parser = ParserAgent()

# Parse PDF
cv = parser.parse_workflow("path/to/resume.pdf")

# View extracted Master CV
print(cv.model_dump_json(indent=2))

# Check completion
print(f"Completion: {cv.metadata.completionPercentage}%")
print(f"Missing fields: {cv.metadata.nullFields}")

# Fill missing fields
user_input = {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890"
}
cv = parser.fill_missing_fields(cv, user_input)
```

## 🛠️ Master CV Schema

### Required Fields
- `name` (string) - Full name
- `email` (string) - Email address
- `phone` (string) - Phone number (10+ digits)
- `location` (object) - {city, country}

### Optional Fields
- `summary` - Professional summary
- `skills` - Array of {name, proficiency, category}
- `experience` - Array of {role, company, startDate, endDate, description}
- `education` - Array of {degree, university, field, graduationYear}
- `certifications` - Array of {name, issuer, issueDate}
- `projects` - Array of {title, description, technologies, links, date}
- `socialLinks` - {linkedin, github, portfolio}
- `languages` - Array of {name, proficiency}

### Metadata
- `source` - "pdf" | "portfolio" | "manual"
- `createdAt` - ISO8601 timestamp
- `updatedAt` - ISO8601 timestamp
- `completionPercentage` - 0-100 %
- `nullFields` - List of missing required fields

## 🔌 API Endpoints

### POST /api/parser/parse-pdf
Parse uploaded PDF resume

**Request:**
```json
{
  "file": "resume.pdf",
  "user_input": {
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

**Response:**
```json
{
  "status": "success",
  "data": {Master CV JSON},
  "missing_fields": ["summary", "projects"],
  "completion": 75
}
```

### POST /api/parser/validate-cv
Validate and fill missing CV fields

**Request:**
```json
{
  "cv": {Master CV object},
  "user_input": {updated fields}
}
```

**Response:**
```json
{
  "status": "success",
  "data": {Updated Master CV},
  "missing_fields": [],
  "completion": 100
}
```

### GET /api/parser/health
Health check

**Response:**
```json
{
  "status": "healthy",
  "service": "parser-agent",
  "version": "1.0"
}
```

## 🤖 LLM Integration

### Claude (Anthropic)
**Used for:** Resume parsing, LLM enhancement, intelligent extraction  
**Model:** `claude-3-5-sonnet-20241022`  
**Temp:** 0.1 (low randomness for structured output)

**Prompt Strategy:**
```
You are a resume parser. Extract all resume information and return ONLY valid JSON.
[Schema definition]
[Resume text]
Return ONLY the JSON object, no other text.
```

### Future LLM Providers

- **Kimi/Qwen** - Local parsing (lower cost, privacy)
- **Gemini** - Lightweight analysis
- **GPT-4** - Code generation and LaTeX

## 🧪 Testing

### Run All Tests
```bash
python test_parser.py
```

### Individual Tests
```python
# Test 1: Text section extraction
from test_parser import test_basic_extraction
test_basic_extraction()

# Test 2: Skill extraction
from test_parser import test_skill_extraction
test_skill_extraction()

# Test 3: Contact info extraction
from test_parser import test_contact_extraction
test_contact_extraction()

# Test 4: Master CV schema
from test_parser import test_master_cv_schema
test_master_cv_schema()

# Test 5: LLM parsing
from test_parser import test_llm_parsing
test_llm_parsing()

# Test 6: Field validation
from test_parser import test_validation
test_validation()
```

## 📝 Example Usage

### Simple PDF Parsing
```python
from parser_agent import ParserAgent

parser = ParserAgent()
cv = parser.parse_workflow("my_resume.pdf")

# Access fields
print(cv.name)              # "John Doe"
print(cv.email)             # "john@example.com"
print(cv.skills[0].name)    # "Python"
print(cv.metadata.completionPercentage)  # 85
```

### Parse + Fill Missing Fields
```python
parser = ParserAgent()

# Step 1: Parse
cv = parser.extract_from_pdf("resume.pdf")

# Step 2: Check what's missing
print(cv.get_missing_fields())  # ["summary", "projects"]

# Step 3: Fill gaps
user_data = {
    "name": "Jane Doe",
    "summary": "Experienced backend engineer"
}
cv = parser.fill_missing_fields(cv, user_data)

# Step 4: Verify completion
print(cv.calculate_completion())  # 92 %
```

### Export Master CV
```python
# As JSON (for storage/transfer)
cv_json = cv.to_json()

# As Pydantic dict
cv_dict = cv.model_dump()

# As formatted JSON string
cv_string = cv.model_dump_json(indent=2)
```

## ⚙️ Configuration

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

### Parser Options
```python
# Custom skill dictionary
SkillExtractor.SKILL_KEYWORDS["technical"].append("rust")

# Custom location detection
ContactInfoExtractor.extract_location(text)
```

## 🐛 Troubleshooting

### PDF Not Extracting Text
- Check PDF is not scanned image (OCR required)
- Verify PDF is readable (not encrypted)
- Try different Python PDF library: `PyPDF2`, `pdfminer`

### LLM Returns Invalid JSON
- Check ANTHROPIC_API_KEY is valid
- Verify API request is not rate-limited
- Try lower complexity resume (fewer sections)
- Fall back to basic extraction (already implemented)

### Skills Not Detected
- Check skill name is in SKILL_KEYWORDS dictionary
- Verify resume text contains exact skill name (case-insensitive)
- Add custom keywords: `SKILL_KEYWORDS["technical"].append("your-skill")`

### Email/Phone Not Extracted
- Check text contains email in standard format (name@domain.com)
- Verify phone includes country code (+1, +91, etc.)
- Regex patterns in `ContactInfoExtractor` can be extended

## 📈 Next Steps

After Phase 1 (Parser) is complete and tested:

1. **Phase 2: Matcher Agent**
   - Search jobs by resume skills
   - Calculate ATS scores for job-to-CV matching
   - Rank jobs by match quality

2. **Phase 3: Tailor Agent**
   - Customize CV for specific job postings
   - Generate LaTeX resume
   - Validate ATS score (must be ≥95)

3. **Phase 4: Apply Flow**
   - Show tailored CV preview
   - One-click redirect to job site
   - Track applications

## 📚 References

- [Pydantic Documentation](https://docs.pydantic.dev/)
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Claude API Reference](https://docs.anthropic.com/)
- [pdfplumber Documentation](https://github.com/jsvine/pdfplumber)

## 👥 Contributors

- Parser Agent implementation with LangGraph
- Schema design by team
- Test suite and documentation

## 📄 License

Same as main FresherFlow project
