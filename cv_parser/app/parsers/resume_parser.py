import json
import re

from pydantic import ValidationError
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.schema.json_resume import JsonResume


def get_llm():
    """
    Use local Llama 3 via Ollama.
    Make sure you ran: `ollama pull llama3` and Ollama is running.
    """
    return ChatOllama(model="llama3", temperature=0)


PROMPT_TEMPLATE = """
You are a CV parsing assistant.

You will receive the FULL TEXT of a candidate's CV/resume.

Your task:
1. Extract the following information:
   - basics: name, email, phone, location (city, countryCode), professional summary
   - work: list of jobs with company, position, startDate, endDate, summary, highlights
   - education: institution, area (field), studyType (degree), startDate, endDate
   - skills: both technical and soft skills
   - certificates: certifications or major achievements
   - languages: languages spoken and fluency level if available

2. Output a SINGLE JSON object that follows this structure exactly:

{{
  "basics": {{
    "name": "...",
    "email": "...",
    "phone": "...",
    "label": "...",
    "location": {{
      "city": "...",
      "countryCode": "..."
    }},
    "summary": "..."
  }},
  "work": [
    {{
      "company": "...",
      "position": "...",
      "startDate": "YYYY-MM",
      "endDate": "YYYY-MM or null",
      "summary": "...",
      "highlights": ["...", "..."]
    }}
  ],
  "education": [],
  "skills": [
    {{
      "name": "Programming Languages",
      "level": "Expert",
      "keywords": ["Python", "Java"]
    }}
  ],
  "certificates": [],
  "languages": [
    {{
      "language": "English",
      "fluency": "Native"
    }}
  ]
}}

Rules:
- Your ENTIRE response MUST be a single valid JSON object.
- DO NOT include any explanations, headings, or text before or after the JSON.
- DO NOT wrap the JSON in markdown code fences (no ```json).
- DO NOT use '...' anywhere in the JSON.
- If some information is missing, use null or an empty array as appropriate.
- Use "YYYY-MM" format when you can infer month and year. If only year is available, use "YYYY-01".

CV TEXT:
----------------
{cv_text}
----------------
"""


def extract_json_block(text: str) -> str:
    """
    Find the first {...} block in the text.
    """
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or start > end:
        raise ValueError("No JSON object found in the model output.")
    return text[start : end + 1]


def clean_json_str(json_str: str) -> str:
    """
    Clean up common non-JSON artifacts from the model output.

    Handles:
    - Removes lines that are just '...' or '...,'
    - Removes trailing commas before closing ']' or '}'.
    - Inserts missing commas between JSON blocks like:
      } "key":  ->  }, "key":
      } {       ->  }, {
      ] "key":  ->  ], "key":
    - Balances missing closing braces/brackets if needed.
    """
    # 1) Remove '...' lines
    cleaned_lines = []
    for line in json_str.splitlines():
        stripped = line.strip()
        if stripped in ("...", "...,"):
            # skip ellipsis lines entirely
            continue
        cleaned_lines.append(line)

    cleaned = "\n".join(cleaned_lines)

    # 2) Remove trailing commas directly before ] or }
    #    e.g. "  },\n  ]" -> "  }\n  ]"
    cleaned = re.sub(r',\s*([\]\}])', r'\1', cleaned)

    # 3) INSERT missing commas between blocks

    # Case A: end of object/array directly followed by a quoted key
    #   "}\n  \"key\""  ->  "},\n  \"key\""
    cleaned = re.sub(r'(\}|\])\s*\n(\s*")', r'\1,\n\2', cleaned)

    # Case B: two objects in an array with no comma
    #   "}\n  {"  ->  "},\n  {"
    cleaned = re.sub(r'\}\s*\n(\s*\{)', r'},\n\1', cleaned)

    # Case C: end of array followed by an object
    #   "]\n  {"  (if an array is followed by an object) -> "],\n  {"
    cleaned = re.sub(r'\]\s*\n(\s*\{)', r'],\n\1', cleaned)

    # 4) Balance braces/brackets if model forgot some closing ones
    open_curly = cleaned.count("{")
    close_curly = cleaned.count("}")
    if close_curly < open_curly:
        cleaned += "}" * (open_curly - close_curly)

    open_sq = cleaned.count("[")
    close_sq = cleaned.count("]")
    if close_sq < open_sq:
        cleaned += "]" * (open_sq - close_sq)

    return cleaned


def parse_resume_text(cv_text: str) -> JsonResume:
    """
    Use a local Llama 3 model (via Ollama) to parse free-form CV text into a JsonResume object.
    """
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    chain = prompt | llm

    response = chain.invoke({"cv_text": cv_text})
    raw_content = response.content

    # DEBUG (optional): uncomment these if you want to inspect
    # print("RAW MODEL OUTPUT:\n", raw_content)

    # 1) Extract JSON-ish block from the LLM output
    json_str = extract_json_block(raw_content)

    # 2) Clean it to fix commas, ellipsis, and brace mismatches
    json_str = clean_json_str(json_str)

    # DEBUG (optional): uncomment to see cleaned JSON before parsing
    # print("CLEANED JSON STRING:\n", json_str)

    # 3) Parse JSON
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Failed to parse JSON from LLM response: {e}\n"
            f"Response content:\n{json_str}"
        )

    # 4) Validate and normalize using our JsonResume schema
    try:
        resume = JsonResume(**data)
    except ValidationError as e:
        raise ValueError(f"Validation error when creating JsonResume: {e}\nData: {data}")

    return resume
