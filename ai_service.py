import os
import json
import random

# Mock AI Service
# If OPENAI_API_KEY is present, we could swap this out, but for the prototype we stick to deterministic mocks
# or simple logic unless the key is really there.

def generate_mock_artifacts(transcript_text):
    """
    Generates deterministic mock artifacts based on the transcript length/content.
    """
    # Simple keyword extraction for "variety"
    keywords = [w for w in transcript_text.split() if len(w) > 5]
    if not keywords:
        keywords = ["Technology", " Innovation", "Scale"]
    
    summary = f"This module covers essential topics including {keywords[0] if keywords else 'IT'} and future trends. " \
              "The instructor explains the core concepts and provides real-world examples of implementation. " \
              "Key focus areas include architectural patterns and best practices."

    # Generate 3 chapters spaced out
    chapters = [
        {"title": "Introduction & Overview", "start_seconds": 0},
        {"title": "Core Concepts: " + (keywords[1].title() if len(keywords) > 1 else "Deep Dive"), "start_seconds": 30},
        {"title": "Key Takeaways & Summary", "start_seconds": 90}
    ]

    takeaways = [
        "Modern IT relies on automation and scalability.",
        "Security must be integrated from the start (Shift Left).",
        "Understanding the trade-offs between speed and stability is crucial."
    ]

    quiz = [
        {
            "question": "What is the primary benefit mentioned in the module?",
            "options": ["Increased Complexity", "Scalability", "Manual Overhead", "Slower Deployments"],
            "correct_index": 1
        },
        {
            "question": "Which strategy is recommended for security?",
            "options": ["Ignore it until production", "Shift Left", "Outsource completely", "Disable firewalls"],
            "correct_index": 1
        }
    ]

    return {
        "summary_text": summary,
        "chapters_json": json.dumps(chapters),
        "takeaways_json": json.dumps(takeaways),
        "quiz_json": json.dumps(quiz)
    }

def generate_artifacts(transcript_text, focus_segment=None):
    api_key = os.environ.get('OPENAI_API_KEY')
    print(f"DEBUG: Generating artifacts. Transcript length: {len(transcript_text)}")
    print(f"DEBUG: API Key present: {bool(api_key)}")
    
    if api_key:
        # TODO: Implement actual OpenAI call here if key is present
        # For this prototype, we will stick to the robust mock to ensure it works locally without keys first.
        # If the user specifically provides a key, we can uncomment/implement the real client.
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            
            prompt = f"Analyze the following transcript and return a JSON object with: summary_text, chapters_json (list of {{title, start_seconds}} - create 3-5 broad, high-level chapters), takeaways_json (list of strings), quiz_json (list of {{question, options, correct_index}}). Transcript: {transcript_text[:4000]}"
            
            if focus_segment:
                prompt += f"\n\nFOCUS: The students are confused around {focus_segment['start']}s to {focus_segment['end']}s. Create a quiz question specifically about this section."

            completion = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            response_data = json.loads(completion.choices[0].message.content)
            
            # Ensure consistency with mock: serialize internal objects to strings
            print("DEBUG: OpenAI generation successful.")
            return {
                "summary_text": response_data.get("summary_text", ""),
                "chapters_json": json.dumps(response_data.get("chapters_json", [])),
                "takeaways_json": json.dumps(response_data.get("takeaways_json", [])),
                "quiz_json": json.dumps(response_data.get("quiz_json", []))
            }
        except Exception as e:
            print(f"DEBUG: OpenAI Error: {e}. Falling back to mock.")
            return generate_mock_artifacts(transcript_text)
            
    return generate_mock_artifacts(transcript_text)
