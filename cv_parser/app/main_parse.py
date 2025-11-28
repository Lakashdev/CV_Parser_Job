import json
from pathlib import Path
from app.parsers.pdf_extractor import extract_text_from_pdf
from app.parsers.resume_parser import parse_resume_text


def parse_single_pdf(pdf_path: str, output_dir:str ="outputs/parsed"):
  
  output_path = Path(output_dir)
  output_path.mkdir(parents=True, exist_ok=True)
  
  text = extract_text_from_pdf(pdf_path)
  resume = parse_resume_text(text)
  file_stem = Path(pdf_path).stem
  out_file = output_path / f"{file_stem}_parsed.json"
  
  with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resume.model_dump(), f, ensure_ascii=False, indent=4)
    
  print(f"Parsed resume saved to: {out_file}")
   

if __name__ == "__main__":
  sample_pdf = r"E:\cv_list\LakashMaharjan_CV.pdf"
  parse_single_pdf(sample_pdf)
