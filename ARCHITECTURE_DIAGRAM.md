# FresherFlow Multi-Agent System - Architecture Diagram

## 🏗️ Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          FresherFlow Frontend (app.js)                       │
│                                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │   Existing   │  │   Existing   │  │   NEW:       │  │   NEW:       │   │
│  │  Job Search  │  │  Filters &   │  │  Resume      │  │  Job Match   │   │
│  │  Component   │  │  Display     │  │  Parser UI   │  │  & Tailor    │   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘   │
│         └───────────────────┬──────────────────────────────────┘            │
│                             │ Fetch API                                     │
└─────────────────────────────┼─────────────────────────────────────────────┘
                              │
                    ┌─────────┴────────┐
                    │                  │
              ┌─────▼─────┐      ┌─────▼──────────┐
              │ Existing  │      │  NEW: Multi-   │
              │ Jobs API  │      │  Agent System  │
              │ (jobs-api │      │  (parser_api.py)
              │   .js)    │      └─────┬──────────┘
              └───────────┘            │
                                       ├─────────────────────┐
                                       │                     │
                                   ┌───▼────────────┐   ┌───▼────────────┐
                                   │ Phase 1:       │   │ Phase 2:       │
                                   │ Parser Agent   │   │ Matcher Agent  │
                                   │ (LangGraph)    │   │ (LangGraph)    │
                                   └────────────────┘   └────────────────┘
                                       │                     │
                                       ▼                     ▼
                                   ┌────────────────┐   ┌────────────────┐
                                   │ Master CV      │   │ Scored Jobs    │
                                   │ (Structured)   │   │ (ATS Ranked)   │
                                   └────────────────┘   └────────────────┘
```

---

## 🤖 Phase 1: Parser Agent - Detailed Flow

```
                           INPUT
                            │
                ┌───────────┴──────────┐
                │                      │
           ┌────▼────┐            ┌───▼────┐
           │   PDF   │            │Portfolio│
           │  File   │            │  URL   │
           └────┬────┘            └───┬────┘
                │                      │
                └───────────┬──────────┘
                            │
              ┌─────────────▼──────────────┐
              │  PDF Text Extraction       │
              │  (pdfplumber)              │
              └─────────────┬──────────────┘
                            │
              ┌─────────────▼──────────────────────┐
              │  Text Preprocessing                │
              │  • Normalize whitespace            │
              │  • Identify sections               │
              │  • Extract raw fields              │
              └─────────────┬──────────────────────┘
                            │
          ┌─────────────────┼─────────────────┐
          │                 │                 │
    ┌─────▼────────┐  ┌────▼─────────┐  ┌───▼──────────┐
    │  Contact     │  │  Skill       │  │  Social Link │
    │  Extractor   │  │  Extractor   │  │  Extractor   │
    │              │  │              │  │              │
    │ • Email      │  │ • Keywords   │  │ • LinkedIn   │
    │ • Phone      │  │ • Proficient │  │ • GitHub     │
    │ • Name       │  │ • Category   │  │ • Portfolio  │
    │ • Location   │  │              │  │              │
    └─────┬────────┘  └────┬─────────┘  └───┬──────────┘
          │                │                 │
          └────────────────┬─────────────────┘
                           │
              ┌────────────▼──────────────┐
              │  LLM Enhancement (Claude) │
              │                           │
              │  Parses extracted data    │
              │  + Resume text            │
              │  → Structured JSON        │
              └────────────┬──────────────┘
                           │
              ┌────────────▼──────────────┐
              │  JSON Validation          │
              │  (Pydantic)               │
              │                           │
              │  • Schema validation      │
              │  • Type checking          │
              │  • Field mapping          │
              └────────────┬──────────────┘
                           │
              ┌────────────▼──────────────┐
              │  Master CV Creation       │
              │                           │
              │  • Fill null fields       │
              │  • Calculate completion % │
              │  • Add metadata           │
              └────────────┬──────────────┘
                           │
                      ┌────▼─────┐
                      │  Missing  │
                      │  Fields?  │
                      └────┬──────┘
                           │
              ┌────────────┴────────────┐
              │                         │
        ┌─────▼──────┐           ┌─────▼──────┐
        │    Yes     │           │     No     │
        └─────┬──────┘           └─────┬──────┘
              │                        │
     ┌────────▼────────┐      ┌────────▼────────┐
     │  Show Form      │      │  Return Master  │
     │  for Missing    │      │  CV (100%)      │
     │  Fields         │      └─────────────────┘
     └────────┬────────┘
              │
     ┌────────▼──────────────┐
     │  User Fills Form      │
     │                       │
     │  • Name               │
     │  • Email              │
     │  • Phone              │
     │  • Location           │
     │  • Skills (optional)  │
     └────────┬──────────────┘
              │
     ┌────────▼──────────────┐
     │  Save Master CV       │
     │  (100% complete)      │
     └────────┬──────────────┘
              │
              ▼
            OUTPUT
         Master CV JSON
```

---

## 📦 Data Flow: Extraction Tools

```
                    Resume Text
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    ┌────────┐    ┌────────┐     ┌────────┐
    │Contact │    │ Skill  │     │ Social │
    │Extract │    │Extract │     │Extract │
    └───┬────┘    └───┬────┘     └───┬────┘
        │             │              │
        ├─ Email      ├─ Keywords    ├─ LinkedIn
        ├─ Phone      ├─ Proficiency ├─ GitHub
        ├─ Name       ├─ Category    ├─ Portfolio
        └─ Location   └─ Count       └─ Custom
        
        Extracted Fields
                │
                ▼
        Partial Master CV
                │
                ▼
    LLM Enhancement (Claude)
                │
        ┌───────┴─────────┐
        │                 │
        ▼                 ▼
    Parse         Merge with
    Complex       Extracted
    Sections      Data
        │                 │
        └────────┬────────┘
                 │
                 ▼
        Validated Master CV
```

---

## 🔀 LLM Integration Point

```
┌──────────────────────────────────────────┐
│       Claude 3.5 Sonnet API Call          │
├──────────────────────────────────────────┤
│                                          │
│  Input:                                  │
│  • Resume text (full)                    │
│  • Master CV schema (for guidance)       │
│  • Extraction prompt                     │
│                                          │
│  Processing:                             │
│  • Low temperature (0.1)                 │
│  • Structured output enforcement         │
│  • JSON response                         │
│                                          │
│  Output:                                 │
│  • Validated JSON                        │
│  • Missing fields handled                │
│  • Structured data                       │
│                                          │
└──────────────────────────────────────────┘
```

---

## 🔄 Phase 1 to Phase 2 Transition

```
┌──────────────────────────────┐
│  Phase 1: Parser Agent       │
│  ✅ Complete & Tested        │
└────────────┬─────────────────┘
             │
             │ OUTPUT:
             │ Master CV (100%)
             │
             ▼
┌──────────────────────────────────┐
│     Phase 2: Matcher Agent       │
│     (Under Development)          │
├──────────────────────────────────┤
│                                  │
│  INPUT: Master CV                │
│  ├─ name, email, phone, location │
│  ├─ skills (with proficiency)    │
│  ├─ experience                   │
│  └─ education                    │
│                                  │
│  PROCESS:                        │
│  1. Search for fresher jobs      │
│  2. Extract job requirements     │
│  3. Calculate ATS score          │
│  4. Rank by match score          │
│                                  │
│  OUTPUT: Scored Job List         │
│  ├─ Job ID, Title, Company       │
│  ├─ Match Score (0-100)          │
│  ├─ Required Skills              │
│  └─ Missing Skills               │
│                                  │
└────────────┬─────────────────────┘
             │
             ▼
┌──────────────────────────────────┐
│     Phase 3: Tailor Agent        │
│     (Design Complete)            │
├──────────────────────────────────┤
│                                  │
│  INPUT:                          │
│  • Master CV (Phase 1)           │
│  • Selected Job (Phase 2)        │
│                                  │
│  PROCESS:                        │
│  1. Extract job keywords         │
│  2. Tailor CV bullets            │
│  3. Generate LaTeX (Jake fmt)    │
│  4. Compile to PDF               │
│  5. Check ATS score              │
│  6. Iterate if < 95              │
│                                  │
│  OUTPUT: Tailored CV PDF         │
│                                  │
└────────────┬─────────────────────┘
             │
             ▼
┌──────────────────────────────────┐
│     Phase 4: Apply Flow          │
│     (Design Complete)            │
├──────────────────────────────────┤
│                                  │
│  INPUT:                          │
│  • Tailored CV (Phase 3)         │
│  • Job Link (Phase 2)            │
│                                  │
│  PROCESS:                        │
│  1. Show CV preview              │
│  2. Confirm application          │
│  3. Download tailored CV         │
│  4. Redirect to job site         │
│  5. Track application            │
│                                  │
│  OUTPUT: User applies to job     │
│                                  │
└──────────────────────────────────┘
```

---

## 🗂️ Class Hierarchy

```
Pydantic Models (master_cv.py)
├─ MasterCV (main schema)
├─ Location
├─ Skill
├─ Experience
├─ Education
├─ Certification
├─ Project
├─ Language
├─ SocialLinks
└─ CVMetadata

Extraction Tools (parser_tools.py)
├─ PDFExtractor
│  ├─ extract_text()
│  └─ extract_sections()
├─ ContactInfoExtractor
│  ├─ extract_email()
│  ├─ extract_phone()
│  ├─ extract_name()
│  └─ extract_location()
├─ SkillExtractor
│  ├─ extract_skills()
│  └─ SKILL_KEYWORDS{}
├─ SocialLinkExtractor
│  └─ extract_social_links()
└─ ResumeParserUnstructured
   └─ parse_pdf()

Parser Agent (parser_agent.py)
└─ ParserAgent
   ├─ extract_from_pdf()
   ├─ extract_from_portfolio()
   ├─ fill_missing_fields()
   └─ parse_workflow()

API (parser_api.py)
└─ parser_bp (Flask Blueprint)
   ├─ parse_pdf()
   ├─ validate_cv()
   └─ health()

UI (resume_parser_ui.html)
└─ ResumeParserUI
   ├─ handleParse()
   ├─ displayReviewForm()
   ├─ handleSaveCV()
   └─ handleCancel()
```

---

## 💾 Data Storage

```
┌─────────────────────────────────────┐
│     Session Storage (Browser)       │
├─────────────────────────────────────┤
│                                     │
│  currentCV: {                       │
│    name: "John Doe",                │
│    email: "john@example.com",       │
│    phone: "+1234567890",            │
│    location: {...},                 │
│    skills: [...],                   │
│    experience: [...],               │
│    metadata: {...}                  │
│  }                                  │
│                                     │
└─────────────────────────────────────┘
         │
         │ (Save to Backend)
         ▼
┌─────────────────────────────────────┐
│     Backend Storage (Future)        │
├─────────────────────────────────────┤
│                                     │
│  Database Tables:                   │
│  • users (id, email, ...)           │
│  • master_cvs (user_id, data, ...)  │
│  • cv_versions (cv_id, version, ...) 
│  • job_matches (cv_id, job_id, ...) │
│  • applications (cv_id, job_id, ...) 
│                                     │
└─────────────────────────────────────┘
```

---

## 🔐 Security Considerations

```
┌────────────────────────────────────────────┐
│        Privacy-First Architecture          │
├────────────────────────────────────────────┤
│                                            │
│  ✅ Resume Data:                           │
│  • Stays in browser until user explicitly  │
│    saves (localStorage or backend)         │
│  • LLM call is one-time (not stored)       │
│  • User controls what's uploaded           │
│                                            │
│  ✅ API Communication:                     │
│  • HTTPS only (production)                 │
│  • API key in backend .env (not frontend)  │
│  • No data logs in API responses           │
│                                            │
│  ✅ Backend Storage (Future):              │
│  • Encrypted at rest                       │
│  • User-specific access control            │
│  • Audit logs for access                   │
│                                            │
│  ⚠️  Future Considerations:                │
│  • GDPR compliance for data deletion       │
│  • Data retention policies                 │
│  • Third-party data sharing consent        │
│                                            │
└────────────────────────────────────────────┘
```

---

## 📊 Scalability Path

```
Phase 1 (Current)
├─ Single user session
├─ In-memory CV storage
├─ Direct LLM API calls
└─ No backend database

     ↓ Scale Up ↓

Phase 2 (Production)
├─ User authentication
├─ Backend API gateway
├─ Database (PostgreSQL)
├─ LLM caching layer
└─ Rate limiting

     ↓ Scale Out ↓

Phase 3 (Enterprise)
├─ Multi-region deployment
├─ Message queue (Redis)
├─ Distributed caching
├─ Batch processing
├─ Admin dashboard
└─ Analytics pipeline
```

---

**Last Updated:** June 16, 2024  
**Status:** Phase 1 Complete, Phase 2-4 Designed
