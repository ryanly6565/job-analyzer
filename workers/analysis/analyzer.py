from collections import Counter

from analysis.base import SkillExtractor
from models.job_posting import JobPosting
from models.skill_frequency import SkillFrequency
from models.analysis_result import AnalysisResult

class SkillAnalyzer:
    """ Analyzer for job postings to collect skill information. """
    def __init__(self, extractor: SkillExtractor):
        self.extractor = extractor

    def analyze(self, postings: list[JobPosting]) -> AnalysisResult:
        """ Analyze a list of postings to retrieve skill count. """
        skills = Counter()
        for posting in postings:
            terms = self.extractor.extract(posting.description)
            skills.update(terms)

        return AnalysisResult(len(postings), dict(skills))
