from collection.greenhouse import GreenhouseCollector
from collection.lever import LeverCollector
from collection.ashby import AshbyCollector
from collection.orchestrator import CollectionOrchestrator

orchestrator = CollectionOrchestrator([
    GreenhouseCollector(),
    LeverCollector(),
    AshbyCollector()
])

url = "https://jobs.ashbyhq.com/cerebras/197ab2bf-2079-4487-aacb-9ebca2848318"

job = orchestrator.collect(url)

print(job)