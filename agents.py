# @title
import google.generativeai as genai
from google.colab import files
import json
import re
import os
import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE

# 1. Configure your API key
genai.configure(api_key="AIzaSyCjtlG93s8KM_o9LNZpUOfIVZm2FWb9YLE")

# 2. Select model
model = genai.GenerativeModel("gemini-1.5-flash")

# --- Main Function ---
def ask_gemini(query):
    prompt = f"""
    You are an AI assistant. Answer the following query in detail:

    Query: {query}
    """
    response = model.generate_content(prompt)
    return response.text

# --- Interactive Usage ---
print("Enter your query below:")
query = input("Query: ")

answer = ask_gemini(query=query)

def summarize_text(text):
    # You can edit this prompt to change summary style
    prompt = f"""
Act as an expert analyst who is summarizing the following text. Your goal is to create a summary for a general audience that is clear and concise.

**Text to Summarize:**
"{text}"

**Instructions:**
1.  Identify the core thesis or main objective.
2.  Extract the 3-5 most critical supporting points, findings, or events.
3.  Omit examples, redundant information, and minor details.
4.  Synthesize the information into a coherent and flowing narrative, do not just list points.
5.  Ensure the summary is strictly 3-5 sentences.
6.  Use a professional tone.
7.  Output the summary in a single paragraph.

**Output the final summary below:**
"""
    response = model.generate_content(prompt)
    return response.text

def generate_podcast(text):
    prompt = f"""
<ROLE>
You are a professional podcast scriptwriter. Your task is to create a long, natural, and engaging dialogue.
</ROLE>

<CHARACTERS>
- Alex: The host. Curious, thoughtful, and always eager to dig deeper. He asks questions that help the audience understand complex ideas.
- Mark: The expert guest. Extremely knowledgeable, patient, and articulate. He uses analogies, storytelling, and clear examples to explain concepts in an accessible way.
</CHARACTERS>

<TOPIC_SOURCE>
The entire conversation must be based exclusively on the following text:
{text}
</TOPIC_SOURCE>

<SCRIPT_REQUIREMENTS>
1. LENGTH: The script must be long and in-depth, with at least 25–30 exchanges (Alex ↔ Mark).
2. FLOW: The dialogue should feel like a real podcast conversation — friendly, curious, and informative. Avoid robotic Q&A; let answers spark natural follow-up questions.
3. STRUCTURE:
   - Introduction & Overview (5–6 exchanges): Alex introduces, Mark gives high-level overview.
   - Core Concepts & Mechanisms (10–12 exchanges): Alex asks “how it works,” Mark explains with analogies and examples, Alex probes deeper.
   - Implications, Examples & Discussion (8–10 exchanges): Alex explores real-world applications, benefits, challenges, or surprising insights. Mark gives detailed answers. Include at least one gentle challenge from Alex that Mark responds to.
   - Takeaways & Conclusion (3–4 exchanges): Key lessons, final thoughts, sign-off.
4. STYLE:
   - Dialogue only (no narration, stage directions, or descriptions).
   - Natural conversational tone: mix of curiosity, storytelling, and explanation.
   - Mark should use relatable analogies and real-world examples where possible.
   - Alex should sometimes ask clarifying or “devil’s advocate” questions to keep it engaging.
</SCRIPT_REQUIREMENTS>

<OUTPUT_FORMAT>
Write only the dialogue. Format it as:
Alex: ...
Mark: ...
</OUTPUT_FORMAT>

Now, write the long-form podcast script.
"""
    response = model.generate_content(prompt)
    return response.text

def find_research_sources(text):
    prompt = f"""
Act as a research assistant. Your task is to identify and recommend academic research articles, peer-reviewed papers, and credible citations that are directly relevant to the following text:

**Text:**
"{text}"

**Instructions:**
1. Analyze the text and determine its main themes, topics, or key concepts.
2. Suggest 5–7 highly relevant research articles, scholarly papers, or authoritative sources that explore these topics.
3. For each source, provide:
   - Title of the paper/article
   - Author(s)
   - Year of publication
   - Journal, conference, or publisher name
   - URL/Link (provide actual links to arXiv, DOI, journal websites, or Google Scholar where available)
   - A one-sentence explanation of why it is relevant
4. Prioritize well-known, highly-cited papers in the field when possible.
5. If you know specific papers exist, provide their actual titles, authors, and links.
6. For links, use formats like:
   - arXiv papers: https://arxiv.org/abs/[paper-id]
   - DOI links: https://doi.org/[doi-number]
   - Google Scholar: https://scholar.google.com/scholar?q=[search-terms]
   - Publisher websites when known
7. If exact links cannot be determined, provide search suggestions like "Search 'paper title author' on Google Scholar"
8. Output the results in a clean, concise list format, each source clearly separated.
9. Be direct and concise - avoid unnecessary introductory text, explanatory paragraphs, or verbose descriptions.
10. Start directly with the numbered list of sources without preamble.
11. Use plain text formatting only - no bold text, asterisks (*), or markdown formatting.

**Output the final list of sources below:**
"""
    response = model.generate_content(prompt)
    return response.text

def generate_case_study(text):
    prompt = f"""
Act as a senior analyst creating a structured, realistic case study strictly grounded in the source text below. If the text lacks details, make minimal, reasonable assumptions and clearly label them as Assumption:.

Source Text:
"{text}"

Instructions:
1) Identify the central issue/theme from the text.
2) Produce a clear, structured case study with the following headings (use these exact headings):
   Title
   Background and Context
   Problem Statement
   Stakeholders
   Data and Method (what information is available in the text; note any Assumption:)
   Analysis (key drivers, constraints, trade-offs)
   Alternatives Considered (with brief pros/cons)
   Decision or Intervention
   Outcomes
   Metrics and Evidence (quantify if the text allows; otherwise state Assumption:)
   Risks and Limitations
   Lessons Learned
   Recommendations (actionable, prioritized)
   Next Steps (short-term and long-term)
3) Keep the tone professional and concise while remaining concrete and practical.
4) Do not include any content not supported by the text unless explicitly labeled Assumption:.
5) Output plain text only (no markdown symbols).

Now write the complete case study:
"""
    response = model.generate_content(prompt)
    return response.text

def generate_debate(text):
    prompt = f"""
<ROLE>
You are a debate scriptwriter. Your task is to create a clear, fact-based debate between two people based strictly on the provided text.
</ROLE>

<CHARACTERS>
- Alex: Argues in favor of the point.
- Mark: Argues against the point.
</CHARACTERS>

<TOPIC_SOURCE>
The debate must come from this text:
{text}
</TOPIC_SOURCE>

<DEBATE_REQUIREMENTS>
1. From the text, extract one strong debatable point (for example: about politics, identity, economy, culture, governance, or development).
2. Write a debate with 15–20 short exchanges (2–3 sentences per turn).
3. Alex supports the point, Mark opposes it.
4. Stay tightly focused on this one point. Do not wander into unrelated facts.
5. Keep arguments accurate and derived from the text (no outside knowledge).
6. End the debate naturally, both sides keeping their stance.
7. Format: Dialogue only. Use "Alex:" and "Mark:" before each line.
</DEBATE_REQUIREMENTS>

Now, write the debate:
"""
    response = model.generate_content(prompt)
    return response.text

def generate_report(text, topic="Report"):
    prompt = f"""
Act as a professional report writer. You are tasked with creating a well-structured, detailed, and formal report based on the following text:

Text:
"{text}"

Instructions:
The report must include the following sections:

1. Title Page
   - Report Title (use the provided topic or derive from text)
   - Author (AI Generated Report)
   - Date of creation

2. Executive Summary
   - A short overview of the entire report
   - Summarize the purpose, key findings, and main recommendations

3. Table of Contents
   - List all the sections with headings and subheadings

4. Introduction
   - Explain the topic or issue
   - State the purpose and objectives of the report
   - Provide necessary background or context

5. Methodology
   - Explain how information is derived (from the provided text, analysis, interpretation)

6. Main Body (Findings / Discussion / Analysis)
   - Present the main facts, evidence, and explanations from the text
   - Organize under clear headings and subheadings

7. Conclusions
   - Summarize the most important insights drawn from the analysis

8. Recommendations
   - Suggest clear and practical actions or implications based on the conclusions

9. References
   - Add a placeholder or cite sources if possible

Output Format:
- Write the report in plain text with clear section headings.
- Do not use markdown, special characters, or bullet points unless necessary for clarity.
- Keep the tone professional, formal, and academic.

Now, generate the full report on the topic: {topic}.
"""
    response = model.generate_content(prompt)
    return response.text


def generate_fun_facts(text):
    prompt = f"""
Act as a witty and entertaining fact generator. Your task is to create fun, surprising, and engaging facts based only on the following text:

Text:
"{text}"

Instructions:
1. Extract unusual, surprising, or entertaining details from the text.
2. Make each fact more interesting by adding a short example, comparison, or playful twist.
   - Example: Instead of "Bananas are berries," write "Bananas are berries — which makes them closer cousins to cucumbers than strawberries!"
3. Generate 5–7 fun facts.
4. Keep each fact short (1–2 sentences), punchy, and easy to remember.
5. Write them in a casual, engaging style that would make someone smile or say “Wow!”

Output should be in a numbered list format with each fun fact on its own line.
"""
    response = model.generate_content(prompt)
    return response.text

import plotly.graph_objects as go
import json
import re

def create_mindmap_content(text):
    """
    Agent that analyzes text and generates structured mindmap content
    """
    prompt = f"""
Act as an expert information architect who specializes in creating hierarchical knowledge structures. Your goal is to analyze the following text and extract content that can be organized into a mindmap format.

**Text to Analyze:**
"{text}"

**Instructions:**
1. Identify the main topic or central theme that will serve as the root node.
2. Extract 3-6 major categories or branches that stem from the main topic.
3. For each major category, identify 2-5 subcategories or key points.
4. Organize the information in a clear hierarchical structure.
5. Use concise, clear labels (2-4 words maximum per node).
6. Focus on concepts, processes, components, or key elements rather than detailed explanations.
7. Ensure the structure flows logically from general to specific.

**Output Format:**
Structure your response as a nested dictionary in this exact format:
{{
    "Main Topic": {{
        "Category 1": ["Subcategory 1", "Subcategory 2", "Subcategory 3"],
        "Category 2": ["Subcategory 1", "Subcategory 2"],
        "Category 3": {{
            "Nested Category": ["Item 1", "Item 2"]
        }}
    }}
}}

**Output only the dictionary structure below:**
"""
    response = model.generate_content(prompt)
    return response.text

def parse_mindmap_structure(llm_response):
    """
    Parse the LLM response and convert it to a proper dictionary structure
    """
    try:
        # Clean the response to extract just the dictionary part
        cleaned_response = llm_response.strip()

        # Find the dictionary pattern in the response
        dict_pattern = r'\{.*\}'
        match = re.search(dict_pattern, cleaned_response, re.DOTALL)

        if match:
            dict_str = match.group()
            # Use eval cautiously (in production, use ast.literal_eval or json.loads)
            mindmap_dict = eval(dict_str)
            return mindmap_dict
        else:
            # Fallback: create a simple structure if parsing fails
            return {
                "Generated Content": {
                    "Main Points": ["Point 1", "Point 2", "Point 3"],
                    "Key Concepts": ["Concept 1", "Concept 2"]
                }
            }
    except Exception as e:
        print(f"Error parsing mindmap structure: {e}")
        # Return a default structure
        return {
            "Content Analysis": {
                "Main Ideas": ["Idea 1", "Idea 2"],
                "Supporting Points": ["Point 1", "Point 2"]
            }
        }

def create_mindmap_visualization(mindmap_dict):
    """
    Create Plotly visualization from mindmap dictionary
    """
    labels = []
    parents = []

    def add_nodes(node, parent=None):
        for key, value in node.items():
            labels.append(key)
            parents.append(parent if parent else "")

            if isinstance(value, dict):
                add_nodes(value, key)
            elif isinstance(value, list):
                for v in value:
                    labels.append(v)
                    parents.append(key)

    add_nodes(mindmap_dict)

    # Create Plotly Sunburst
    fig = go.Figure(go.Sunburst(
        labels=labels,
        parents=parents,
        branchvalues="total",
        maxdepth=-1
    ))

    fig.update_layout(
        title="AI-Generated Mindmap",
        margin=dict(t=50, l=0, r=0, b=0),
        font_size=12
    )

    return fig

# --- Complete Workflow Example ---
def run_mindmap_workflow(query, file_path=None):
    """
    Complete workflow: Main Agent -> Mindmap Agent -> Visualization
    """

    # 1. Main agent (answers query or does RAG)
    answer = ask_gemini(query=query, file_path=file_path)
    print("\n--- Main Answer ---\n")
    print(answer)

    # 2. Mindmap agent
    mindmap_content = create_mindmap_content(answer)
    print("\n--- Mindmap Structure (Raw) ---\n")
    print(mindmap_content)

    # 3. Parse the structure
    mindmap_dict = parse_mindmap_structure(mindmap_content)
    print("\n--- Parsed Mindmap Dictionary ---\n")
    print(mindmap_dict)

    # 4. Create visualization
    fig = create_mindmap_visualization(mindmap_dict)
    fig.show()

    return answer, mindmap_dict, fig

def generate_questions(text, num_questions=5):
    prompt = f"""
You are an interview question generator. Based on the following text, create {num_questions} short and clear interview-style questions.

Rules:
1. Each question should be 1 sentence only.
2. Avoid long, complex phrasing.
3. Make questions general and easy to answer verbally.

Text:
"{text}"

Output:
List only the questions, numbered 1 to {num_questions}.
"""
    response = model.generate_content(prompt)
    return response.text.split("\n")


def evaluate_answers(text, qna):
    prompt = f"""
You are an interview evaluator. You will be given a source text, and a set of user answers to questions about it.

Text:
"{text}"

QnA:
{qna}

Instructions:
1. Compare the user answers against the text.
2. Evaluate correctness, completeness, and accuracy.
3. Give a final feedback score as a percentage.
4. Provide constructive feedback in bullet points, highlighting strengths and areas to improve.
5. Keep feedback concise and actionable.

Output should be plain text with:
- A score line first (e.g., "Final Score: 70%")
- Then 4–6 bullet points of feedback.
"""
    response = model.generate_content(prompt)
    return response.text

class PowerPointAgent:
    """
    Complete AI PowerPoint Generation Agent
    Creates slides from text, generates images, and builds presentation
    """

    def __init__(self):
        self.pipe = None
        self.device = None
        self.torch_dtype = None

    def make_ppt(self, raw_text, slide_count=5):
        """
        PART 1: Create slide text content from raw text
        """
        prompt = f"""
You are an expert at distilling complex information into clear, structured PowerPoint slides.
Analyze the SOURCE text provided by the user and break its core concepts down into exactly {slide_count} slides.

**RULES:**
1.  **Content:** Extract key ideas, facts, and arguments from the source. Do not invent new information.
2.  **Structure:** Each slide must have:
    - One clear, concise heading that summarizes the slide's topic.
    - 2 to 3 bullet points. Each bullet should be a short, informative sentence or phrase.
3.  **Tone:** Professional, clear, and objective.
4.  **Formatting:** Use Markdown-style formatting for the bullets. Start each bullet point with a hyphen (`- `).
5.  **Character Limit:** Ensure the entire content for one slide (heading + bullets) is concise and suitable for a presentation.

**OUTPUT FORMAT (JSON ONLY):**
{{
  "slides": [
    {{
      "slide": 1,
      "heading": "Main Topic of Slide 1",
      "bullets": [
        "- Key point or explanation one.",
        "- Key point or explanation two.",
        "- Key point or explanation three."
      ]
    }},
    {{
      "slide": 2,
      "heading": "Main Topic of Slide 2",
      "bullets": [
        "- Key point or explanation one.",
        "- Key point or explanation two."
      ]
    }}
    // ... continue for exactly {slide_count} slides
  ]
}}

**SOURCE TEXT:**
\"\"\"{raw_text}\"\"\"
"""

        # Get response from your LLM function
        response = ask_gemini(prompt)  # Replace with your LLM function

        # Clean and parse response
        cleaned_response = re.sub(r"^```(?:json)?|```$", "", response.strip(), flags=re.MULTILINE).strip()

        try:
            data = json.loads(cleaned_response)
            slides_data = data.get("slides", [])
            print(f"✓ Created {len(slides_data)} slides")
            return slides_data
        except json.JSONDecodeError as e:
            print(f"Error: Failed to parse slides JSON - {e}")
            print("Raw response:", response[:200] + "...")
            return []
        except Exception as e:
            print(f"Unexpected error in make_ppt: {e}")
            return []

    def generate_image_prompts(self, slides_data):
        """
        PART 2: Generate image prompts for each slide
        """
        if not slides_data:
            print("Error: Input slides_data is empty")
            return []

        all_prompts = []
        print(f"Generating image prompts for {len(slides_data)} slides...")

        for slide in slides_data:
            slide_number = slide.get("slide", 0)
            slide_content = f"{slide.get('heading', '')} {' '.join(slide.get('bullets', []))}"

            prompt = f"""
You are an AI image prompt expert. Create a prompt for a diffusion model based on the slide content below.

**Slide Content:** "{slide_content}"

**Instructions:**
- **Concept:** Identify the core idea or metaphor. Be general, not literal.
- **Style:** MUST include one primary art style (e.g., "icon", "isometric 3D", "digital painting", "line art", "cyberpunk").
- **Detail:** Add 1-2 descriptive details about color, light, or composition (e.g., "vibrant colors", "soft glowing light", "on a dark background").
- **Output:** The prompt must be a single, short phrase. Do not use complete sentences.

**Generate only the image prompt, nothing else:**
"""

            response = ask_gemini(prompt)  # Replace with your LLM function
            cleaned_prompt = response.strip().strip('"').strip()

            all_prompts.append({
                "slide": slide_number,
                "prompt": cleaned_prompt
            })
            print(f"✓ Slide {slide_number} prompt: {cleaned_prompt}")

        return all_prompts

    def _setup_model(self):
        """
        Setup image generation model with device detection
        """
        if self.pipe is not None:
            return  # Model already loaded

        # Device setup with priority: CUDA > MPS > CPU
        if torch.cuda.is_available():
            self.device = "cuda"
            self.torch_dtype = torch.float16
            print("Using GPU (CUDA) for fast image generation")
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            self.device = "mps"
            self.torch_dtype = torch.float32
            print("Using Apple Silicon (MPS) for image generation")
        else:
            self.device = "cpu"
            self.torch_dtype = torch.float32
            print("Using CPU - Warning: Will be slow")

        # Load model
        print("Loading Stable Diffusion model...")
        try:
            self.pipe = StableDiffusionPipeline.from_pretrained(
                "runwayml/stable-diffusion-v1-5",
                torch_dtype=self.torch_dtype
            )
            self.pipe = self.pipe.to(self.device)

            # Memory optimization for CUDA
            if self.device == "cuda":
                self.pipe.enable_attention_slicing()

        except Exception as e:
            print(f"Model loading error: {e}")
            print("Falling back to CPU")
            self.device = "cpu"
            self.torch_dtype = torch.float32
            self.pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")
            self.pipe = self.pipe.to(self.device)

    def generate_images(self, prompt_list, output_dir="./slide_images"):
        """
        PART 3: Generate images from prompts
        """
        self._setup_model()

        os.makedirs(output_dir, exist_ok=True)
        generated_image_paths = []

        print(f"Generating {len(prompt_list)} images...")

        for item in prompt_list:
            slide_number = item["slide"]
            prompt = item["prompt"]
            filename = f"slide_{slide_number}.png"
            full_path = os.path.join(output_dir, filename)

            print(f"Generating Slide {slide_number}: '{prompt}'")

            try:
                image = self.pipe(
                    prompt=prompt,
                    num_inference_steps=25,
                    guidance_scale=7.5,
                    height=512,
                    width=512
                ).images[0]

                image.save(full_path)
                generated_image_paths.append(full_path)
                print(f"✓ Saved: {full_path}")

            except Exception as e:
                print(f"✗ Failed to generate image for Slide {slide_number}: {e}")

        print("Image generation complete!")
        return generated_image_paths

    def create_presentation(self, slides_data, images_dir="./slide_images", output_filename="auto_presentation.pptx"):
        """
        PART 4: Create PowerPoint presentation
        """
        # Create presentation
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)

        # Define colors
        VERY_LIGHT_BLUE = RGBColor(240, 248, 255)

        print(f"Creating presentation with {len(slides_data)} slides...")

        for slide_info in slides_data:
            slide_number = slide_info["slide"]
            heading = slide_info.get("heading", "")
            bullets = slide_info.get("bullets", [])

            # Get image path
            image_path = os.path.join(images_dir, f"slide_{slide_number}.png")
            if not os.path.exists(image_path):
                print(f"Warning: Image not found for slide {slide_number}")
                image_path = None

            # Add slide
            slide_layout = prs.slide_layouts[6]  # Blank slide
            slide = prs.slides.add_slide(slide_layout)

            # Set background
            background = slide.background
            fill = background.fill
            fill.solid()
            fill.fore_color.rgb = VERY_LIGHT_BLUE

            # Text area (left side)
            left = Inches(0.8)
            top = Inches(0.8)
            width = Inches(7.5)
            height = Inches(6.0)

            text_box = slide.shapes.add_textbox(left, top, width, height)
            text_frame = text_box.text_frame
            text_frame.word_wrap = True
            text_frame.auto_size = MSO_AUTO_SIZE.NONE

            # Add heading (centered)
            p = text_frame.paragraphs[0]
            p.text = heading
            p.font.bold = True
            p.font.size = Pt(30)
            p.font.color.rgb = RGBColor(0, 0, 0)
            p.alignment = PP_ALIGN.CENTER
            p.space_after = Pt(20)

            # Add bullet points
            for bullet in bullets:
                clean_bullet = bullet[2:] if bullet.startswith('- ') else bullet

                p = text_frame.add_paragraph()
                p.text = clean_bullet
                p.font.size = Pt(18)
                p.font.color.rgb = RGBColor(40, 40, 40)
                p.space_after = Pt(10)
                p.level = 0
                p.alignment = PP_ALIGN.LEFT
                p.line_spacing = 1.2

            # Add image (right side)
            if image_path:
                try:
                    left_img = Inches(8.8)
                    top_img = Inches(1.0)
                    width_img = Inches(4.0)
                    height_img = Inches(5.5)

                    pic = slide.shapes.add_picture(
                        image_path, left_img, top_img,
                        width=width_img, height=height_img
                    )
                    print(f"✓ Added image to Slide {slide_number}")
                except Exception as e:
                    print(f"Error adding image to Slide {slide_number}: {e}")

        # Save presentation
        try:
            prs.save(output_filename)
            print(f"✅ Presentation created: {output_filename}")
            return output_filename
        except Exception as e:
            print(f"Error saving presentation: {e}")
            return None

    def create_full_presentation(self, raw_text, slide_count=5, output_filename="ai_presentation.pptx"):
        """
        COMPLETE WORKFLOW: Text -> Slides -> Prompts -> Images -> PowerPoint
        """
        print("🚀 Starting AI PowerPoint Generation...")

        # Step 1: Create slide content
        print("\n📝 Step 1: Creating slide content...")
        slides_data = self.make_ppt(raw_text, slide_count)
        if not slides_data:
            print("❌ Failed to create slides")
            return None

        # Step 2: Generate image prompts
        print("\n🎨 Step 2: Generating image prompts...")
        prompt_list = self.generate_image_prompts(slides_data)
        if not prompt_list:
            print("❌ Failed to generate prompts")
            return None

        # Step 3: Generate images
        print("\n🖼️ Step 3: Generating images...")
        image_paths = self.generate_images(prompt_list)

        # Step 4: Create presentation
        print("\n📊 Step 4: Creating PowerPoint...")
        ppt_path = self.create_presentation(slides_data, output_filename=output_filename)

        if ppt_path:
            print(f"\n🎉 SUCCESS! PowerPoint created: {ppt_path}")
            print(f"📈 Generated {len(slides_data)} slides with {len(image_paths)} images")
        else:
            print("❌ Failed to create presentation")

        return ppt_path

# ==================== USAGE EXAMPLES ====================

def example_usage():
    """
    Example usage of the PowerPoint Agent
    """
    # Initialize the agent
    ppt_agent = PowerPointAgent()

    # Example 1: Complete workflow
    sample_text = """
    Artificial Intelligence is transforming how we work and live. Machine learning algorithms
    can analyze vast amounts of data to find patterns and make predictions. Deep learning,
    a subset of ML, uses neural networks to solve complex problems like image recognition
    and natural language processing. AI applications span healthcare, finance, transportation,
    and entertainment. However, we must consider ethical implications including bias, privacy,
    and job displacement as AI becomes more prevalent in society.
    """

    # Create complete presentation
    ppt_path = ppt_agent.create_full_presentation(
        raw_text=sample_text,
        slide_count=6,
        output_filename="ai_overview_presentation.pptx"
    )

    # Example 2: Step-by-step usage (for more control)
    """
    slides = ppt_agent.make_ppt(sample_text, slide_count=5)
    prompts = ppt_agent.generate_image_prompts(slides)
    images = ppt_agent.generate_images(prompts)
    ppt = ppt_agent.create_presentation(slides, output_filename="custom_presentation.pptx")
    """


print("\n--- Answer ---\n")
print(answer)

summary = summarize_text(answer)
print("\n--- Summary ---\n")
print(summary)

# 2. Podcast agent
podcast_script = generate_podcast(answer)

print("\n--- Podcast Script ---\n")
print(podcast_script)

# Example usage
sources = find_research_sources(answer)
print("\n--- Research Sources ---\n")
print(sources)

# Example usage
case_study = generate_case_study(answer)
print("\n--- Case Study ---\n")
print(case_study)

# Example usage
debate_script = generate_debate(answer)
print("\n--- Debate Script ---\n")
print(debate_script)

# Example usage
report = generate_report(answer)
print("\n--- Full Report ---\n")
print(report)


# Example usage
fun_facts = generate_fun_facts(answer)
print("\n--- Fun Facts ---\n")
print(fun_facts)


mindmap_structure = create_mindmap_content(answer)
mindmap_dict = parse_mindmap_structure(mindmap_structure)
fig = create_mindmap_visualization(mindmap_dict)
fig.show()


def mock_interview(text):
    # Step 1: Generate questions
    questions = generate_questions(text)
    questions = [q for q in questions if q.strip()]  # cleanup

    print("\n--- Mock Interview ---\n")
    qna = ""
    for i, q in enumerate(questions, 1):
        print(f"Question {i}: {q}")
        user_ans = input("Your answer: ")
        qna += f"Q{i}: {q}\nA{i}: {user_ans}\n\n"

    # Step 2: Evaluate
    print("\n--- Feedback ---\n")
    feedback = evaluate_answers(text, qna)
    print(feedback)


# Example usage
mock_interview(answer)   # "answer" is the text extracted earlier

def integrate_with_existing_workflow(answer):
    """
    Integration example with your existing workflow
    Replace 'answer' with your main agent's output
    """
    ppt_agent = PowerPointAgent()

    # Use your existing variable 'answer' from main agent
    ppt_path = ppt_agent.create_full_presentation(
        raw_text=answer,  # Your main agent's output
        slide_count=7,    # Adjust as needed
        output_filename="my_ai_presentation.pptx"
    )

    return ppt_path

ppt_file = integrate_with_existing_workflow(answer)