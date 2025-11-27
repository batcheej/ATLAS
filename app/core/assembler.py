import os
import shutil
from typing import Dict, Any

class HTML5Assembler:
    def __init__(self, output_dir: str = "app/static/lessons"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def assemble_lesson(self, lesson_plan: Dict[str, Any], modules_content: list[Dict[str, Any]]) -> str:
        """
        Create the HTML structure for the lesson.
        """
        import re
        lesson_id = lesson_plan.get("title", "lesson").replace(" ", "_").lower()
        # Remove only Windows-invalid path characters: < > : " / \ | ? *
        lesson_id = re.sub(r'[<>:"/\\|?*]', '_', lesson_id)
        lesson_path = os.path.join(self.output_dir, lesson_id)
        os.makedirs(lesson_path, exist_ok=True)
        
        # Create index.html
        html_content = self._generate_html(lesson_plan, modules_content)
        
        with open(os.path.join(lesson_path, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # URL-encode the lesson_id for proper browser access
        from urllib.parse import quote
        return f"/static/lessons/{quote(lesson_id)}/index.html"

    def _generate_html(self, plan: Dict[str, Any], modules: list[Dict[str, Any]]) -> str:
        title = plan.get("title", "Interactive Lesson")
        objectives = plan.get("learning_objectives", [])
        
        nav_items = ""
        content_sections = ""
        
        for i, module in enumerate(modules):
            module_id = f"module_{i}"
            nav_items += f'<li><a href="#{module_id}">{module["title"]}</a></li>'
            
            section_content = f'<section id="{module_id}" class="module-card">'
            section_content += f'<div class="module-header"><span class="module-number">Module {i+1}</span><h2>{module["title"]}</h2></div>'
            section_content += '<div class="module-content">'
            
            for section in module["sections"]:
                section_content += f'<div class="content-block">'
                section_content += f'<h3 class="topic-title">{section["topic"]}</h3>'
                
                # Parse content into paragraphs and lists
                content_html = section["content"]
                # Convert markdown-style formatting to HTML if needed
                content_html = content_html.replace("**", "<strong>").replace("**", "</strong>")
                content_html = content_html.replace("*   ", "<li>").replace("* ", "<li>")
                
                # Wrap in proper HTML structure
                paragraphs = content_html.split('\n\n')
                formatted_content = ""
                for para in paragraphs:
                    if para.strip():
                        if '<li>' in para:
                            formatted_content += f'<ul class="content-list">{para}</ul>'
                        elif para.startswith('#'):
                            formatted_content += f'<h4>{para.replace("#", "").strip()}</h4>'
                        else:
                            formatted_content += f'<p>{para.strip()}</p>'
                
                section_content += f'<div class="content-text">{formatted_content}</div>'
                
                if section.get("image_url"):
                    section_content += f'<div class="image-container"><img src="{section["image_url"]}" alt="{section["topic"]}" loading="lazy"></div>'
                    
                section_content += '</div>'
            
            # Add Activity
            if module.get("activity_code"):
                section_content += f'<div class="activity-wrapper"><div class="activity-header"><span class="activity-icon">🎯</span><h3>Interactive Activity</h3></div>{module["activity_code"]}</div>'
            
            section_content += '</div></section>'
            content_sections += section_content

        objectives_html = ""
        if objectives:
            objectives_html = '<div class="objectives"><h3>Learning Objectives</h3><ul>' + ''.join([f'<li>{obj}</li>' for obj in objectives]) + '</ul></div>'

        template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{ 
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.7; 
            color: #2d3748;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding-bottom: 80px;
        }}
        
        header {{ 
            background: rgba(255, 255, 255, 0.98);
            backdrop-filter: blur(10px);
            padding: 2rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.07);
            border-bottom: 3px solid #667eea;
        }}
        
        header h1 {{ 
            font-size: 2rem;
            font-weight: 700;
            color: #1a202c;
            margin-bottom: 0.5rem;
        }}
        
        .objectives {{
            background: #f7fafc;
            padding: 1.5rem;
            border-radius: 12px;
            margin-top: 1rem;
            border-left: 4px solid #667eea;
        }}
        
        .objectives h3 {{
            color: #667eea;
            font-size: 1rem;
            font-weight: 600;
            margin-bottom: 0.75rem;
        }}
        
        .objectives ul {{
            list-style: none;
            padding: 0;
        }}
        
        .objectives li {{
            padding: 0.5rem 0;
            padding-left: 1.5rem;
            position: relative;
        }}
        
        .objectives li:before {{
            content: "✓";
            position: absolute;
            left: 0;
            color: #48bb78;
            font-weight: bold;
        }}
        
        nav {{ 
            background: rgba(255, 255, 255, 0.95);
            padding: 1rem;
            position: sticky;
            top: 0;
            z-index: 100;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }}
        
        nav ul {{ 
            list-style: none;
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 1rem;
            max-width: 1200px;
            margin: 0 auto;
        }}
        
        nav a {{ 
            color: #4a5568;
            text-decoration: none;
            font-weight: 500;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            transition: all 0.2s;
            font-size: 0.9rem;
        }}
        
        nav a:hover {{
            background: #667eea;
            color: white;
            transform: translateY(-2px);
        }}
        
        main {{ 
            max-width: 900px;
            margin: 2rem auto;
            padding: 0 1rem;
        }}
        
        .module-card {{ 
            background: white;
            padding: 0;
            margin-bottom: 2rem;
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            overflow: hidden;
            transition: transform 0.3s, box-shadow 0.3s;
        }}
        
        .module-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
        }}
        
        .module-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 2rem;
            position: relative;
        }}
        
        .module-number {{
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }}
        
        .module-header h2 {{
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0;
        }}
        
        .module-content {{
            padding: 2rem;
        }}
        
        .content-block {{
            margin-bottom: 2.5rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid #e2e8f0;
        }}
        
        .content-block:last-child {{
            border-bottom: none;
        }}
        
        .topic-title {{
            color: #2d3748;
            font-size: 1.35rem;
            font-weight: 600;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #e2e8f0;
        }}
        
        .content-text {{
            color: #4a5568;
            font-size: 1rem;
            line-height: 1.8;
        }}
        
        .content-text p {{
            margin-bottom: 1rem;
        }}
        
        .content-text h4 {{
            color: #2d3748;
            font-size: 1.1rem;
            font-weight: 600;
            margin: 1.5rem 0 0.75rem 0;
        }}
        
        /* Structured Content Styles */
        .overview {{
            background: #edf2f7;
            padding: 1rem 1.25rem;
            border-left: 4px solid #667eea;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            font-size: 1.05rem;
            line-height: 1.7;
            color: #2d3748;
        }}
        
        .key-points {{
            list-style: none;
            padding: 0;
            margin: 1.5rem 0;
            background: #f7fafc;
            border-radius: 12px;
            padding: 1.5rem;
        }}
        
        .key-points li {{
            padding: 0.75rem 0 0.75rem 2.5rem;
            position: relative;
            line-height: 1.7;
            font-size: 1rem;
            color: #4a5568;
            border-bottom: 1px solid #e2e8f0;
        }}
        
        .key-points li:last-child {{
            border-bottom: none;
        }}
        
        .key-points li:before {{
            content: "✓";
            position: absolute;
            left: 0.5rem;
            color: #48bb78;
            font-weight: bold;
            font-size: 1.3rem;
            background: #c6f6d5;
            width: 1.5rem;
            height: 1.5rem;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1rem;
        }}
        
        .takeaway {{
            background: linear-gradient(135deg, #fef5e7 0%, #fdebd0 100%);
            padding: 1rem 1.25rem;
            border-left: 4px solid #f39c12;
            border-radius: 8px;
            margin-top: 1.5rem;
            font-size: 1rem;
            line-height: 1.7;
            color: #2d3748;
        }}
        
        .takeaway strong {{
            color: #f39c12;
        }}
        
        .content-list {{
            list-style: none;
            padding: 0;
            margin: 1rem 0;
        }}
        
        .content-list li {{
            padding: 0.75rem 0 0.75rem 2rem;
            position: relative;
            line-height: 1.6;
        }}
        
        .content-list li:before {{
            content: "→";
            position: absolute;
            left: 0;
            color: #667eea;
            font-weight: bold;
            font-size: 1.2rem;
        }}
        
        .image-container {{ 
            text-align: center;
            margin: 2rem 0;
            padding: 1rem;
            background: #f7fafc;
            border-radius: 12px;
        }}
        
        img {{ 
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        
        .activity-wrapper {{
            margin-top: 2rem;
            background: linear-gradient(135deg, #fef5e7 0%, #fdebd0 100%);
            border-radius: 12px;
            overflow: hidden;
            border: 2px solid #f39c12;
        }}
        
        .activity-header {{
            background: #f39c12;
            color: white;
            padding: 1rem 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }}
        
        .activity-icon {{
            font-size: 1.5rem;
        }}
        
        .activity-header h3 {{
            margin: 0;
            font-size: 1.25rem;
            font-weight: 600;
        }}
        
        .activity-container {{
            padding: 1.5rem;
            background: white;
        }}
        
        /* Gamification Bar */
        #gamification-bar {{ 
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background: rgba(26, 32, 44, 0.98);
            backdrop-filter: blur(10px);
            color: white;
            padding: 1rem;
            display: flex;
            justify-content: space-around;
            align-items: center;
            z-index: 1000;
            box-shadow: 0 -4px 12px rgba(0,0,0,0.15);
        }}
        
        #score-display {{ 
            font-size: 1.1rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        #score {{
            color: #fbbf24;
            font-size: 1.3rem;
        }}
        
        .progress-container {{ 
            width: 250px;
            background: rgba(255,255,255,0.1);
            height: 12px;
            border-radius: 6px;
            overflow: hidden;
        }}
        
        .progress-bar {{ 
            height: 100%;
            background: linear-gradient(90deg, #48bb78 0%, #38a169 100%);
            width: 0%;
            transition: width 0.5s ease;
            border-radius: 6px;
        }}
        
        #completion-status {{
            font-size: 0.95rem;
            font-weight: 500;
        }}
        
        #completed-count {{
            color: #48bb78;
            font-weight: 700;
        }}
        
        @media (max-width: 768px) {{
            header h1 {{ font-size: 1.5rem; }}
            .module-header h2 {{ font-size: 1.35rem; }}
            nav ul {{ flex-direction: column; align-items: center; }}
            #gamification-bar {{ flex-direction: column; gap: 0.75rem; padding: 0.75rem; }}
            .progress-container {{ width: 100%; }}
        }}
    </style>
</head>
<body>
    <header>
        <h1>{title}</h1>
        {objectives_html}
    </header>
    <nav>
        <ul>
            {nav_items}
        </ul>
    </nav>
    <main>
        {content_sections}
    </main>
    
    <div id="gamification-bar">
        <div id="score-display">🏆 Score: <span id="score">0</span></div>
        <div class="progress-container">
            <div class="progress-bar" id="progress"></div>
        </div>
        <div id="completion-status">Modules: <span id="completed-count">0</span>/{len(modules)}</div>
    </div>

    <script>
        // Gamification Engine
        let score = 0;
        let completedModules = new Set();
        const totalModules = {len(modules)};
        
        function updateUI() {{
            document.getElementById('score').innerText = score;
            document.getElementById('completed-count').innerText = completedModules.size;
            const progress = (completedModules.size / totalModules) * 100;
            document.getElementById('progress').style.width = progress + '%';
            
            if (completedModules.size === totalModules) {{
                setTimeout(() => {{
                    alert("🎉 Congratulations! You have completed the entire lesson!");
                }}, 500);
            }}
        }}
        
        // Global function for activities to call
        window.markModuleComplete = function(moduleTitle) {{
            if (!completedModules.has(moduleTitle)) {{
                completedModules.add(moduleTitle);
                score += 100;
                alert("✅ Module Completed! +100 Points");
                updateUI();
            }}
        }};
        
        window.addPoints = function(points) {{
            score += points;
            updateUI();
        }};
        
        // Smooth scroll for navigation
        document.querySelectorAll('nav a').forEach(anchor => {{
            anchor.addEventListener('click', function (e) {{
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
            }});
        }});
    </script>
</body>
</html>
        """
        return template
