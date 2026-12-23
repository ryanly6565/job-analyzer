import os
from dotenv import load_dotenv

from discovery.exa import ExaSearchProvider
from collection.greenhouse import GreenhouseCollector
from collection.lever import LeverCollector
from collection.ashby import AshbyCollector
from collection.orchestrator import CollectionOrchestrator
from pipeline import JobSearchPipeline
from analysis.analyzer import SkillAnalyzer
from analysis.dictionary import DictionaryExtractor
from filtering.postings import filter_postings


def main():
    load_dotenv()

    keywords = "Software Developer"
    location = "Toronto"
    seniority = "Junior"
    limit = 10

    provider = ExaSearchProvider(os.environ["EXA_API_KEY"])

    orchestrator = CollectionOrchestrator([
        GreenhouseCollector(),
        LeverCollector(),
        AshbyCollector()
    ])

    pipeline = JobSearchPipeline(provider, orchestrator)

    # Discover and collect job postings.
    result = pipeline.run(
        keywords=keywords,
        location=location,
        seniority=seniority,
        limit=limit
    )

    # Filter collected postings based on location and seniority.
    filtered_postings = filter_postings(
        result.postings,
        location,
        seniority
    )

    print(f"\nSuccessful postings: {len(result.postings)}")
    print(f"Failed collections: {len(result.failures)}")
    print(f"Excluded postings: {len(result.postings) - len(filtered_postings)}")
    print(f"Accepted postings: {len(filtered_postings)}")

    # Display accepted job postings.
    for posting in filtered_postings:
        print("\n" + "=" * 80)
        print(f"Title: {posting.title}")
        print(f"Company: {posting.company}")
        print(f"Location: {posting.location}")
        print(f"Source: {posting.source}")
        print(f"URL: {posting.url}")
        print(f"\nDescription:\n{posting.description[:500]}")

    # Display excluded job postings.
    excluded_postings = [
        posting for posting in result.postings
        if posting not in filtered_postings
    ]

    if excluded_postings:
        print("\n" + "=" * 80)
        print("Excluded Postings:")

        for posting in excluded_postings:
            print(f"\nTitle: {posting.title}")
            print(f"Company: {posting.company}")
            print(f"Location: {posting.location}")
            print(f"URL: {posting.url}")

    # Display collection failures.
    if result.failures:
        print("\n" + "=" * 80)
        print("Collection Failures:")

        for failure in result.failures:
            print(f"\nURL: {failure.url}")
            print(f"Reason: {failure.reason}")

    # Analyze skills from accepted job postings.
    analyzer = SkillAnalyzer(DictionaryExtractor())
    analysis = analyzer.analyze(filtered_postings)

    ranked_skills = sorted(
        analysis.frequencies.items(),
        key=lambda item: (-item[1], item[0])
    )

    # Display skill frequency analysis.
    print("\n" + "=" * 80)
    print("Skill Frequency Analysis")
    print(f"Total postings analyzed: {analysis.total_postings}")

    if not ranked_skills:
        print("No skills identified.")
    else:
        print(f"\n{'Skill':<35} {'Count':>8} {'Percentage':>12}")
        print("-" * 60)

        for skill, count in ranked_skills[:20]:
            percentage = count / analysis.total_postings * 100

            print(f"{skill:<35} {count:>8} {percentage:>11.1f}%")


if __name__ == "__main__":
    main()