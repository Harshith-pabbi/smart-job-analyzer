import unittest
from io import BytesIO
import zipfile

from ats_rules import calculate_ats_score
from keyword_matcher import extract_skills, keyword_overlap
from pdf_utils import MAX_UPLOAD_BYTES, extract_text_from_docx, validate_resume_upload


class AtsRulesTests(unittest.TestCase):
    def setUp(self):
        self.resume = """
        Summary
        Backend engineer with 5 years of Python and FastAPI experience.
        Skills
        Python, FastAPI, PostgreSQL, Docker, AWS
        Experience
        Built REST APIs and led microservices projects.
        Education
        Bachelor of Computer Science
        """
        self.jd = """
        Senior Backend Engineer
        5+ years of Python and FastAPI.
        Required: PostgreSQL, Docker, Kubernetes, AWS.
        Nice to have: Terraform.
        """

    def test_resume_score_calculation(self):
        result = calculate_ats_score(self.resume, self.jd)
        self.assertGreaterEqual(result["overall_score"], 0)
        self.assertLessEqual(result["overall_score"], 100)
        self.assertEqual(
            set(result["breakdown"]),
            {
                "resume_parsing_quality",
                "keyword_relevance",
                "skills_relevance",
                "resume_structure",
                "experience_relevance",
            },
        )

    def test_matching_and_missing_keyword_detection(self):
        matching, missing = keyword_overlap(self.resume, self.jd)
        self.assertTrue(any("python" == item for item in matching))
        self.assertTrue(any("kubernetes" == item for item in missing))

    def test_matching_and_missing_skills_detection(self):
        matching, missing = extract_skills(self.resume), extract_skills(self.jd)
        self.assertIn("python", matching)
        self.assertIn("kubernetes", missing)

    def test_empty_resume_handling(self):
        result = calculate_ats_score("", self.jd)
        self.assertEqual(result["overall_score"], 0)
        self.assertIn("No resume text", " ".join(result["formatting_issues"]))

    def test_empty_job_description_handling(self):
        result = calculate_ats_score(self.resume, "")
        self.assertGreaterEqual(result["overall_score"], 0)
        self.assertEqual(result["missing_skills"], [])

    def test_invalid_file_handling(self):
        with self.assertRaises(ValueError):
            validate_resume_upload("resume.txt", 100)
        with self.assertRaises(ValueError):
            validate_resume_upload("resume.pdf", MAX_UPLOAD_BYTES + 1)
        with self.assertRaises(ValueError):
            validate_resume_upload("resume.docx", 0)
        self.assertEqual(validate_resume_upload("resume.PDF", 100), "pdf")

    def test_docx_text_extraction(self):
        document_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:body><w:p><w:r><w:t>Python FastAPI Resume</w:t></w:r></w:p></w:body>'
            '</w:document>'
        )
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("word/document.xml", document_xml)
        buffer.seek(0)
        self.assertEqual(extract_text_from_docx(buffer), "Python FastAPI Resume")


if __name__ == "__main__":
    unittest.main()
