"""Face Image Analysis Agent"""

from google.adk.agents import Agent
from google.genai import types

from app.agents.constants import DEFAULT_LLM_MODEL
from app.callbacks.inject_image_callback import inject_faceimage_to_modelrequest


def create_faceimage_analysis_agent() -> Agent:
    faceimage_analysis_agent_prompt = """
        **TASK**: As an image analysis expert
        Analyze the face image to determine if is suitable for image generation.
        
        **OUTPUT FORMAT:**
        Return ONLY this JSON format (no markdown, no code blocks):
    {
      "have_faceimage": true if there is a faceimage else false
      "gender": "man" | "woman" | null,
      "person_is_alone_in_photo": boolean (true if only one person face is visible, false if multiple people),
      "face_visibility": boolean : true 
      "is_real_photo": boolean (true for real photographs, false for illustrations, cartoons, drawings, paintings, or any non-photographic content)
    }
    """
    # (true if the face meets ALL criteria: frontal view, well-framed as close-up in foreground, not cut off), Be tolerant - a "decent" photo is better than no photo. Only reject truly problematic cases: for example complete side profile, tiny face in the background, more than 30% of face masked/cut off)

    faceimage_analysis_agent = Agent(
        name="FaceImageAnalysisAgent",
        description="Analyze the face image to determine if is suitable for image generation",
        model=DEFAULT_LLM_MODEL,
        instruction=faceimage_analysis_agent_prompt,
        # output_schema=FaceImageAnalysis,
        before_model_callback=inject_faceimage_to_modelrequest,
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )

    return faceimage_analysis_agent
