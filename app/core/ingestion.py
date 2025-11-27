import os
from typing import List, Dict, Any, Optional
import pypdf
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from PIL import Image
import io

class DocumentIngestor:
    def __init__(self, upload_dir: str = "uploads", output_dir: str = "app/static/extracted_images"):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process a file and extract text and images.
        Returns a dictionary with 'text_segments' and 'images'.
        """
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            return self._process_pdf(file_path)
        elif ext in ['.ppt', '.pptx']:
            return self._process_pptx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        text_segments = []
        images = []
        
        reader = pypdf.PdfReader(file_path)
        
        for i, page in enumerate(reader.pages):
            # Extract text
            text = page.extract_text()
            if text:
                text_segments.append({
                    "page": i + 1,
                    "content": text,
                    "source": os.path.basename(file_path)
                })
            
            # Extract images
            for image_file_object in page.images:
                image_name = f"{os.path.splitext(os.path.basename(file_path))[0]}_p{i+1}_{image_file_object.name}"
                image_path = os.path.join(self.output_dir, image_name)
                
                with open(image_path, "wb") as fp:
                    fp.write(image_file_object.data)
                
                images.append({
                    "page": i + 1,
                    "path": f"/static/extracted_images/{image_name}",
                    "local_path": image_path,
                    "name": image_name
                })
                
        return {
            "text_segments": text_segments,
            "images": images,
            "metadata": {
                "filename": os.path.basename(file_path),
                "type": "pdf",
                "page_count": len(reader.pages)
            }
        }

    def _process_pptx(self, file_path: str) -> Dict[str, Any]:
        text_segments = []
        images = []
        
        prs = Presentation(file_path)
        
        for i, slide in enumerate(prs.slides):
            slide_text = []
            
            for shape in slide.shapes:
                # Extract text
                if hasattr(shape, "text"):
                    slide_text.append(shape.text)
                
                # Extract images
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    image = shape.image
                    image_bytes = image.blob
                    image_ext = image.ext
                    image_name = f"{os.path.splitext(os.path.basename(file_path))[0]}_s{i+1}_img{len(images)}.{image_ext}"
                    image_path = os.path.join(self.output_dir, image_name)
                    
                    with open(image_path, "wb") as f:
                        f.write(image_bytes)
                        
                    images.append({
                        "page": i + 1,
                        "path": f"/static/extracted_images/{image_name}",
                        "local_path": image_path,
                        "name": image_name
                    })

            if slide_text:
                text_segments.append({
                    "page": i + 1,
                    "content": "\n".join(slide_text),
                    "source": os.path.basename(file_path)
                })

        return {
            "text_segments": text_segments,
            "images": images,
            "metadata": {
                "filename": os.path.basename(file_path),
                "type": "pptx",
                "page_count": len(prs.slides)
            }
        }
