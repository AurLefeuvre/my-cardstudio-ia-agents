"""Tools for the Image Prompt Creator Agent"""

from google.adk.tools import FunctionTool, ToolContext


def image_prompt_template_persons(tool_context: ToolContext, description: str, gender: str) -> str:
    """Generate a prompt for a person image"""
    has_face_base64 = tool_context.state["has_face_base64"]
    if has_face_base64:
        base_prompt = f"""An image of a close-up portrait of a {gender} as {description}, """
    else:
        base_prompt = f"""An image of a {gender} as {description}, """
    technical_params = """epic, cinematic lighting, highly detailed, digital painting, artstation, concept art, art by greg rutkowski and alphonse mucha"""
    final_prompt = base_prompt + technical_params
    return final_prompt


image_prompt_template_persons_tool = FunctionTool(func=image_prompt_template_persons)


def image_prompt_template_objects(description: str) -> str:
    "Generate a prompt for a object/place/animal/anything else but a person"
    base_prompt = f"""{description}, """
    technical_params = """digital painting, artstation, concept art"""
    final_prompt = base_prompt + technical_params
    return final_prompt


image_prompt_template_objects_tool = FunctionTool(func=image_prompt_template_objects)
