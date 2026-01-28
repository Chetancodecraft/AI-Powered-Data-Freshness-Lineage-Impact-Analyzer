import json
import sys
from dotenv import load_dotenv
load_dotenv()


from lineage.lineage_builder import LineageBuilder
from freshness.freshness_checker import FreshnessChecker
from rca.classifier import RCAClassifier
from impact.impact_analyzer import ImpactAnalyzer
from rca.summarizer import LLMRCASummarizer
def run(event_path: str) -> None:
    with open(event_path) as f:
        event = json.load(f)

    lineage_builder = LineageBuilder()
    freshness_checker = FreshnessChecker()
    rca_classifier = RCAClassifier()
    impact_analyzer = ImpactAnalyzer()
    
    # FIX 1: Initialize the class you imported
    summarizer = LLMRCASummarizer() 

    impacted_entities = lineage_builder.get_downstream_entities(
        event["pipeline_name"]
    )

    freshness_result = freshness_checker.evaluate(
        impacted_entities,
        event
    )

    rca_result = rca_classifier.classify(event)

    # FIX 2: Use the 'summarizer' instance you just created
    # Note: Check if the method is called 'summarize' or 'generate_summary' 
    # in your rca/summarizer.py file.
    llm_summary = summarizer.summarize(event, rca_result) 

    final_report = impact_analyzer.build(
        event,
        impacted_entities,
        freshness_result,
        rca_result,
        llm_summary
    )
    
    print(json.dumps(final_report, indent=2))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/orchestrator.py <path_to_json>")
    else:
        run(sys.argv[1])