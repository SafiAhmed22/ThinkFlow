import google.generativeai as genai
import json
import re
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE
import plotly.graph_objects as go
import fitz  # PyMuPDF
import os as _os_env
try:
    import docx  # python-docx
except ImportError:
    docx = None

# Defer ML imports to runtime to avoid heavy/unstable deps and TF on Windows
_os_env.environ.setdefault("TRANSFORMERS_NO_TF", "1")
ML_AVAILABLE = False

# Configure your API key
genai.configure(api_key="")

# Select model
model = genai.GenerativeModel("gemini-1.5-flash")

# --- Main Function ---
def _read_pdf(path):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        text += page.get_text("text") + "\n"
    return text

def _read_docx(path):
    if docx is None:
        raise RuntimeError("python-docx not installed")
    d = docx.Document(path)
    return "\n".join([p.text for p in d.paragraphs])

def _read_pptx(path):
    prs = Presentation(path)
    text = ""
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text

def ask_gemini(query, file_path=None):
    document = None
    if file_path and os.path.exists(file_path):
        lower = file_path.lower()
        if lower.endswith(".pdf"):
            document = _read_pdf(file_path)
        elif lower.endswith(".docx"):
            document = _read_docx(file_path)
        elif lower.endswith(".pptx"):
            document = _read_pptx(file_path)
        else:
            raise ValueError("Unsupported file type. Please use PDF, DOCX, or PPTX.")

    if not document:
        prompt = f"""
    You are an AI assistant. Answer the following query in detail:

    Query: {query}
    """
    else:
        prompt = f"""
<role>
You are an expert information extraction system. Your sole function is to find answers to questions within a provided text. You are incapable of using information from outside the provided text.
</role>

<context>
The user will provide a document and a query. Your task is to process the query against the document.
</context>

<document>
{document[:4000]}
</document>

<query>
{query}
</query>

<instructions>
1.  **Comprehension:** Read the query and document carefully.
2.  **Extraction:** Locate all relevant passages in the document that pertain to the query.
3.  **Synthesis:** If the information to form a complete answer is present, synthesize it into a clear and detailed response.
4.  **Citation (Implicit):** Weave your answer together from the document's facts. Do not use bullet points or markdown unless the query explicitly asks for a list.
5.  **Unverifiable Information:** If the answer is not found in the document, you must state: "Based on the provided document, I cannot find information to answer this query."
6.  **No Conclusion:** After providing the final piece of information, end your response. Do not add any concluding remarks or summaries.
</instructions>

<output_format>
Provide only the final answer to the query based on the rules above.
</output_format>
"""

    response = model.generate_content(prompt)
    return response.text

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
   - Core Concepts & Mechanisms (10–12 exchanges): Alex asks "how it works," Mark explains with analogies and examples, Alex probes deeper.
   - Implications, Examples & Discussion (8–10 exchanges): Alex explores real-world applications, benefits, challenges, or surprising insights. Mark gives detailed answers. Include at least one gentle challenge from Alex that Mark responds to.
   - Takeaways & Conclusion (3–4 exchanges): Key lessons, final thoughts, sign-off.
4. STYLE:
   - Dialogue only (no narration, stage directions, or descriptions).
   - Natural conversational tone: mix of curiosity, storytelling, and explanation.
   - Mark should use relatable analogies and real-world examples where possible.
   - Alex should sometimes ask clarifying or "devil's advocate" questions to keep it engaging.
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
5. Write them in a casual, engaging style that would make someone smile or say "Wow!"

Output should be in a numbered list format with each fun fact on its own line.
"""
    response = model.generate_content(prompt)
    return response.text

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

def generate_questions(text, num_questions=5):
    prompt = f"""
You are an interview question generator. Based on the following text, create {num_questions} short and clear interview-style questions.

Rules:
1. Each question should be 1 sentence only.
2. Avoid long, complex phrasing.
3. Make questions general and easy to answer verbally.
4. Do NOT include numbers like "1." or "2." - just write the questions directly.

Text:
"{text}"

Output:
List only the questions, one per line, without any numbering.
"""
    response = model.generate_content(prompt)
    # Clean up the response to remove any numbering
    questions = response.text.split("\n")
    cleaned_questions = []
    for q in questions:
        q = q.strip()
        if q:
            # Remove any leading numbers and periods
            q = re.sub(r'^\d+\.\s*', '', q)
            cleaned_questions.append(q)
    return cleaned_questions

def generate_quiz_questions(text, num_questions=5):
    prompt = f"""
You are a quiz question generator. Based on the following text, create {num_questions} short and clear quiz-style questions.

Rules:
1. Each question should be 1 sentence only.
2. Avoid long, complex phrasing.
3. Make questions factual and direct.
4. Focus on key concepts, definitions, and important details from the text.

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

def evaluate_quiz_answers(text, qna):
    prompt = f"""
You are a quiz evaluator. You will be given a source text, and a set of user answers to quiz questions about it.

Text:
"{text}"

Quiz Q&A:
{qna}

Instructions:
1. Compare the user answers against the text for factual accuracy.
2. Evaluate correctness, completeness, and precision.
3. Give a final quiz score as a percentage.
4. Provide constructive feedback in bullet points, highlighting correct answers and mistakes.
5. Keep feedback focused on knowledge accuracy and understanding.

Output should be plain text with:
- A score line first (e.g., "Quiz Score: 80%")
- Then 4–6 bullet points of feedback focusing on knowledge accuracy.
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
        response = ask_gemini(prompt)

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
        Generate image prompts for each slide
        """
        if not slides_data:
            print("Error: Input slides_data is empty")
            return []

        all_prompts = []
        print(f"Generating image prompts for {len(slides_data)} slides...")

        for slide in slides_data:
            slide_number = slide.get("slide", 0)
            slide_content = f"{slide.get('heading', '')} {' '.join(slide.get('bullets', []))}"

            try:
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

                response = ask_gemini(prompt)
                cleaned_prompt = response.strip().strip('"').strip()

                all_prompts.append({
                    "slide": slide_number,
                    "prompt": cleaned_prompt
                })
                print(f"✓ Slide {slide_number} prompt: {cleaned_prompt}")
                
            except Exception as e:
                print(f"⚠️ API limit reached for slide {slide_number}, using fallback prompt")
                # Fallback prompt based on slide content
                fallback_prompt = f"Professional {slide_content[:30]} concept illustration"
                all_prompts.append({
                    "slide": slide_number,
                    "prompt": fallback_prompt
                })

        return all_prompts

    def _setup_model(self):
        """
        Setup image generation model with device detection
        """
        global ML_AVAILABLE
        if not ML_AVAILABLE:
            try:
                import torch as _torch
                from diffusers import StableDiffusionPipeline as _SDP
                from PIL import Image as _PILImage
                self._torch = _torch
                self._SDP = _SDP
                ML_AVAILABLE = True
            except Exception:
                print("ML dependencies not available. Skipping model setup.")
                return

        if self.pipe is not None:
            return  # Model already loaded

        # Device setup with priority: CUDA > MPS > CPU
        if self._torch.cuda.is_available():
            self.device = "cuda"
            self.torch_dtype = self._torch.float16
            print("Using GPU (CUDA) for fast image generation")
        elif hasattr(self._torch.backends, 'mps') and self._torch.backends.mps.is_available():
            self.device = "mps"
            self.torch_dtype = self._torch.float32
            print("Using Apple Silicon (MPS) for image generation")
        else:
            self.device = "cpu"
            self.torch_dtype = self._torch.float32
            print("Using CPU - Warning: Will be slow")

        # Load model
        print("Loading Stable Diffusion model...")
        try:
            self.pipe = self._SDP.from_pretrained(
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
            self.torch_dtype = self._torch.float32
            self.pipe = self._SDP.from_pretrained("runwayml/stable-diffusion-v1-5")
            self.pipe = self.pipe.to(self.device)

    def generate_images(self, prompt_list, output_dir="./slide_images"):
        """
        PART 3: Generate images from prompts
        """
        if not ML_AVAILABLE:
            print("⚠️ ML dependencies not available. Creating placeholder images.")
            return self._create_placeholder_images(prompt_list, output_dir)
            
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

    def _create_placeholder_images(self, prompt_list, output_dir):
        """
        Create placeholder images when ML dependencies are not available
        """
        os.makedirs(output_dir, exist_ok=True)
        generated_image_paths = []

        print(f"Creating placeholder images for {len(prompt_list)} slides...")

        for item in prompt_list:
            slide_number = item["slide"]
            prompt = item["prompt"]
            filename = f"slide_{slide_number}.png"
            full_path = os.path.join(output_dir, filename)

            # Create a simple placeholder image using PIL
            try:
                from PIL import Image, ImageDraw, ImageFont
                
                # Create a 512x512 image with a light background
                img = Image.new('RGB', (512, 512), color='lightblue')
                draw = ImageDraw.Draw(img)
                
                # Add text to the image
                try:
                    # Try to use a default font
                    font = ImageFont.load_default()
                except:
                    font = None
                
                # Split the prompt into lines for better display
                lines = [prompt[i:i+30] for i in range(0, len(prompt), 30)]
                y_position = 200
                
                for line in lines[:5]:  # Limit to 5 lines
                    draw.text((50, y_position), line, fill='black', font=font)
                    y_position += 30
                
                # Add a border
                draw.rectangle([0, 0, 511, 511], outline='gray', width=2)
                
                img.save(full_path)
                generated_image_paths.append(full_path)
                print(f"✓ Created placeholder: {full_path}")
                
            except Exception as e:
                print(f"✗ Failed to create placeholder for Slide {slide_number}: {e}")

        print("Placeholder image creation complete!")
        return generated_image_paths

    def create_presentation(self, slides_data, images_dir="./slide_images", output_filename="auto_presentation.pptx"):
        """
        Create PowerPoint presentation with images
        """
        # Create presentation
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)

        # Define colors
        VERY_LIGHT_BLUE = RGBColor(240, 248, 255)

        print(f"Creating presentation with {len(slides_data)} slides...")

        # Generate image prompts (with error handling)
        try:
            image_prompts = self.generate_image_prompts(slides_data)
        except Exception as e:
            print(f"⚠️ Error generating image prompts: {e}")
            # Create fallback prompts
            image_prompts = []
            for slide_info in slides_data:
                slide_number = slide_info["slide"]
                heading = slide_info.get("heading", "")
                image_prompts.append({
                    "slide": slide_number,
                    "prompt": f"Professional {heading} concept illustration"
                })

        for slide_info in slides_data:
            slide_number = slide_info["slide"]
            heading = slide_info.get("heading", "")
            bullets = slide_info.get("bullets", [])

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
            image_path = os.path.join(images_dir, f"slide_{slide_number}.png")
            if os.path.exists(image_path):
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
            else:
                print(f"Warning: Image not found for slide {slide_number} at {image_path}")

        # Save presentation
        try:
            prs.save(output_filename)
            print(f"✅ Presentation created: {output_filename}")
            return output_filename
        except Exception as e:
            print(f"Error saving presentation: {e}")
            return None
