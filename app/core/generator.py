from typing import List, Dict, Any
import json
from app.services.llm_client import OllamaClient
from app.core.rag import RAGPipeline

class LessonGenerator:
    def __init__(self):
        self.llm = OllamaClient()
        self.rag = RAGPipeline() # This might need to be passed in or singleton

    def generate_lesson_plan(self, filename: str, topic: str = "") -> Dict[str, Any]:
        """
        Generate a high-level lesson plan based on the document content.
        """
        # 1. Retrieve context
        context_docs = self.rag.query(f"Overview of {filename} {topic}", n_results=10)
        context = "\n\n".join(context_docs)

        # 2. Prompt for structure
        prompt = f"""
        You are an expert Instructional Designer. Create a detailed lesson plan for a training module based on the following content.
        
        Content Context:
        {context}
        
        The lesson plan should be a JSON object with the following structure:
        {{
            "title": "Lesson Title",
            "learning_objectives": ["obj1", "obj2"],
            "modules": [
                {{
                    "title": "Module Title",
                    "topics": ["topic1", "topic2"],
                    "activity_idea": "Description of an interactive activity"
                }}
            ]
        }}
        
        Return ONLY valid JSON.
        """
        
        from app.core.config import get_settings
        model = get_settings().llm_model
        
        try:
            response = self.llm.generate(model=model, prompt=prompt, format="json")
            return json.loads(response)
        except Exception as e:
            return {"error": f"Generation failed: {str(e)}", "raw": ""}
    
    def _format_structured_content(self, raw_content: str) -> str:
        """
        Parse and format the structured content from LLM.
        """
        import re
        
        # Extract sections
        overview_match = re.search(r'<overview>(.*?)</overview>', raw_content, re.DOTALL)
        keypoints_match = re.search(r'<keypoints>(.*?)</keypoints>', raw_content, re.DOTALL)
        takeaway_match = re.search(r'<takeaway>(.*?)</takeaway>', raw_content, re.DOTALL)
        
        html = ""
        
        if overview_match:
            overview = overview_match.group(1).strip()
            html += f'<div class="overview">{overview}</div>'
        
        if keypoints_match:
            keypoints = keypoints_match.group(1).strip()
            # Clean up bullet points
            keypoints = keypoints.replace('•', '').replace('*', '')
            points = [p.strip() for p in keypoints.split('\n') if p.strip()]
            html += '<ul class="key-points">'
            for point in points:
                html += f'<li>{point}</li>'
            html += '</ul>'
        
        if takeaway_match:
            takeaway = takeaway_match.group(1).strip()
            html += f'<div class="takeaway"><strong>💡 Key Takeaway:</strong> {takeaway}</div>'
        
        # Fallback if parsing fails
        if not html:
            # Just return the raw content cleaned up
            html = raw_content.replace('<overview>', '').replace('</overview>', '')
            html = html.replace('<keypoints>', '').replace('</keypoints>', '')
            html = html.replace('<takeaway>', '').replace('</takeaway>', '')
        
        return html

    def generate_module_content(self, module_title: str, topics: List[str], activity_idea: str = "") -> Dict[str, Any]:
        """
        Generate content for a specific module.
        """
        content_sections = []
        
        for topic in topics:
            # RAG for specific topic
            context_docs = self.rag.query(topic, n_results=3)
            context = "\n".join(context_docs)
            
            prompt = f"""
            Create concise, scannable learning content for: "{topic}"
            
            Context from source material:
            {context[:1500]}
            
            CRITICAL REQUIREMENTS:
            1. Start with a 1-2 sentence overview
            2. Create 3-5 KEY POINTS as a bulleted list (each point should be ONE clear sentence)
            3. Add a "Key Takeaway" box with 1-2 sentences
            4. Keep total length under 200 words
            5. Use clear, simple language
            6. NO long paragraphs - break everything into digestible chunks
            
            FORMAT EXACTLY LIKE THIS:
            
            <overview>Brief 1-2 sentence introduction to the topic.</overview>
            
            <keypoints>
            • First key point in one clear sentence
            • Second key point in one clear sentence
            • Third key point in one clear sentence
            </keypoints>
            
            <takeaway>One sentence summarizing the most important thing to remember.</takeaway>
            
            Output ONLY the content in the format above. No extra text.
            """
            
            from app.core.config import get_settings
            model = get_settings().llm_model
            
            # Generate text content
            raw_content = self.llm.generate(model=model, prompt=prompt)
            
            # Parse the structured content
            content = self._format_structured_content(raw_content)
            
            # Check if image is needed
            image_prompt_query = f"""
            Based on the following content, suggest a prompt for an AI image generator to create a relevant visual.
            If no image is needed, return "NO_IMAGE".
            
            Content:
            {content[:500]}...
            
            Prompt:
            """
            image_prompt = self.llm.generate(model=model, prompt=image_prompt_query).strip()
            
            image_url = None
            if get_settings().enable_comfyui and image_prompt != "NO_IMAGE" and len(image_prompt) > 10:
                try:
                    from app.services.image_client import ComfyUIClient
                    import json
                    import random
                    
                    image_client = ComfyUIClient()
                    
                    # Load workflow
                    with open("app/workflows/t2i.json", "r") as f:
                        workflow = json.load(f)
                    
                    # Inject prompt (Node 6 is CLIPTextEncode positive)
                    workflow["6"]["inputs"]["text"] = image_prompt
                    # Randomize seed (Node 3 is KSampler)
                    workflow["3"]["inputs"]["seed"] = random.randint(1, 1000000000000)
                    
                    # Generate
                    image_data = image_client.generate_image(workflow)
                    
                    if image_data:
                        # Save image
                        import os
                        import uuid
                        filename = f"gen_{uuid.uuid4()}.png"
                        filepath = f"app/static/generated/{filename}"
                        os.makedirs("app/static/generated", exist_ok=True)
                        
                        with open(filepath, "wb") as f:
                            f.write(image_data)
                            
                        image_url = f"/static/generated/{filename}"
                except Exception as e:
                    print(f"Image generation failed: {e}")
                
            content_sections.append({
                "topic": topic,
                "content": content,
                "image_prompt": image_prompt,
                "image_url": image_url
            })
            
        # Generate Activity if idea exists
        activity_code = ""
        if activity_idea:
            # Create unique ID for this activity
            activity_id = abs(hash(module_title)) % 1000000
            
            activity_prompt = f"""
            Create a FULLY FUNCTIONAL, gamified HTML/JavaScript activity for: "{activity_idea}"
            
            Context: {context[:800]}
            
            CRITICAL REQUIREMENTS:
            1. Must include ALL necessary HTML input elements (buttons, text inputs, checkboxes, radio buttons, etc.)
            2. Must have clear instructions for the user
            3. Must provide immediate feedback when user interacts
            4. Must call markModuleComplete('{module_title}') when user successfully completes the activity
            5. Must be visually appealing with colors and styling
            6. Must include a score/points system
            7. IMPORTANT: Use unique IDs and function names with suffix "_{activity_id}" to avoid conflicts
            
            CHOOSE ONE OF THESE ACTIVITY TYPES:
            
            A) MULTIPLE CHOICE QUIZ:
            - 3-5 questions with radio buttons
            - Submit button that checks answers
            - Shows score and feedback
            - Example structure:
              <div id="activity_{activity_id}">
                <h4>Question 1: [question text]</h4>
                <label><input type="radio" name="q1_{activity_id}" value="a"> Option A</label><br>
                <label><input type="radio" name="q1_{activity_id}" value="b"> Option B</label><br>
                <button onclick="checkAnswers_{activity_id}()">Submit Answers</button>
                <div id="feedback_{activity_id}"></div>
              </div>
            
            B) FILL IN THE BLANK:
            - 3-5 sentences with blank text inputs
            - Check button validates answers
            - Shows which are correct/incorrect
            
            C) DRAG AND DROP MATCHING:
            - Match terms to definitions
            - Use simple click-to-select approach
            - Highlight correct/incorrect matches
            
            D) TRUE/FALSE STATEMENTS:
            - 5-7 statements with True/False buttons
            - Instant feedback on each
            - Running score counter
            
            REQUIRED JAVASCRIPT STRUCTURE (use unique function name):
            <script>
            let activityScore_{activity_id} = 0;
            
            function checkAnswers_{activity_id}() {{
                // Check logic here
                let correct = 0;
                // ... validation ...
                
                if (correct >= threshold) {{
                    activityScore_{activity_id} = correct * 10;
                    document.getElementById('feedback_{activity_id}').innerHTML = 
                        '<div style="color: green; font-weight: bold;">✅ Great job! You scored ' + activityScore_{activity_id} + ' points!</div>';
                    markModuleComplete('{module_title}');
                }} else {{
                    document.getElementById('feedback_{activity_id}').innerHTML = 
                        '<div style="color: orange;">Try again! You got ' + correct + ' correct.</div>';
                }}
            }}
            </script>
            
            REQUIRED STYLING:
            - Use inline styles or <style> tag with unique ID selector #activity_{activity_id}
            - Make buttons colorful (green for submit, blue for options)
            - Add hover effects
            - Use padding and margins for spacing
            
            CRITICAL: All IDs, function names, and element names MUST include the suffix "_{activity_id}" to be unique.
            
            Output ONLY the complete, functional HTML component. No explanations.
            """
            
            try:
                activity_code = self.llm.generate(model=get_settings().llm_model, prompt=activity_prompt)
                
                # Strip markdown code blocks if present
                if "```" in activity_code:
                    activity_code = activity_code.split("```")[1]
                    if activity_code.startswith("html"):
                        activity_code = activity_code[4:]
                activity_code = activity_code.strip()
                
                # Remove any explanatory text that appears after the closing </div>, </script>, or </style> tag
                # Find the last </div>, </script>, or </style> tag
                import re
                last_closing_tags = [m.end() for m in re.finditer(r'</(?:div|script|style)>', activity_code)]
                if last_closing_tags:
                    # Keep only up to the last closing tag
                    activity_code = activity_code[:last_closing_tags[-1]]
                    
            except Exception as e:
                print(f"Activity generation failed: {e}")

        return {
            "title": module_title,
            "sections": content_sections,
            "activity_code": activity_code
        }
